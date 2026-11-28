from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from django.conf import settings
from django.core.files.storage import default_storage
from datetime import datetime, timedelta
from decimal import Decimal
from functools import wraps
import json
import re

from .models import (
    UserProfile, ParkingFacility, ParkingFloor, ParkingSlot,
    Booking, Payment, PenaltyPayment, Review, Reward, Favorite, ContactMessage
)
from .forms import UserRegistrationForm, ContactForm, ReviewForm, FacilityAdminForm
from .utils import generate_qr_code_base64, calculate_parking_quote
from .sql_sync import sync_facilities_to_sql
from .automations import run_system_automations, calculate_booking_overstay, calculate_hospital_document_penalty
from .dsa_min_heap import execute_emergency_priority_dispatch, PRIORITY_TIER_CONFIG
from .ai_assistant import ParkEaseAICopilot

def is_staff_or_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    profile = getattr(user, 'profile', None)
    return profile and profile.role in ['staff', 'admin']

def admin_required(view_func):
    """
    Strict security boundary:
    - Unauthenticated visitors are redirected to the dedicated /admin-portal/login/.
    - Regular authenticated customers are immediately blocked with HTTP 403 Forbidden!
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Security Gateway: Please authenticate with administrator credentials.")
            return redirect(f"/admin-portal/login/?next={request.path}")
        if not is_staff_or_admin(request.user):
            return render(request, '403.html', status=403)
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# --- PUBLIC VIEWS ---

def home_view(request):
    featured_facilities = ParkingFacility.objects.filter(is_active=True, is_featured=True)[:4]
    all_facilities = ParkingFacility.objects.filter(is_active=True)
    
    total_facilities = all_facilities.count()
    total_slots = ParkingSlot.objects.count()
    available_slots = ParkingSlot.objects.filter(status='available').count()
    total_bookings = Booking.objects.count()
    
    recent_reviews = Review.objects.select_related('facility', 'user')[:4]
    
    context = {
        'featured_facilities': featured_facilities,
        'total_facilities': total_facilities,
        'total_slots': total_slots,
        'available_slots': available_slots,
        'total_bookings': total_bookings + 1280, # Adding legacy count for social proof
        'recent_reviews': recent_reviews,
    }
    return render(request, 'home.html', context)


def facilities_view(request):
    query = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    vehicle_type = request.GET.get('vehicle_type', '').strip()
    ev_only = request.GET.get('ev_only') == '1'
    sort_by = request.GET.get('sort_by', 'featured')
    
    facilities = ParkingFacility.objects.filter(is_active=True)

    if query:
        facilities = facilities.filter(
            Q(name__icontains=query) | Q(address__icontains=query) | Q(city__icontains=query)
        )
    if city:
        facilities = facilities.filter(city__icontains=city)
    if ev_only:
        facilities = facilities.filter(ev_charging_available=True)

    if sort_by == 'price_asc':
        facilities = facilities.order_by('hourly_rate')
    elif sort_by == 'price_desc':
        facilities = facilities.order_by('-hourly_rate')
    elif sort_by == 'rating':
        facilities = facilities.order_by('-rating')
    else:
        facilities = facilities.order_by('-is_featured', '-rating')

    # Build Map JSON Data
    map_facilities = []
    for f in facilities:
        map_facilities.append({
            'name': f.name,
            'slug': f.slug,
            'address': f.address,
            'city': f.city,
            'lat': f.latitude,
            'lng': f.longitude,
            'rate': str(f.hourly_rate),
            'available': f.available_slots_count,
            'total': f.total_slots_count,
            'rating': f.rating,
            'image': f.image_url,
            'ev': f.ev_charging_available,
        })

    # Available cities for quick pills
    cities = ParkingFacility.objects.values_list('city', flat=True).distinct()

    context = {
        'facilities': facilities,
        'query': query,
        'city': city,
        'vehicle_type': vehicle_type,
        'ev_only': ev_only,
        'sort_by': sort_by,
        'map_facilities_json': json.dumps(map_facilities),
        'cities': cities,
    }
    return render(request, 'facilities.html', context)


def facility_detail_view(request, slug):
    facility = get_object_or_404(ParkingFacility, slug=slug, is_active=True)
    floors = facility.floors.prefetch_related('slots').all()
    reviews = facility.reviews.select_related('user').all()
    
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, facility=facility).exists()
    
    # Active floor selection
    floor_id = request.GET.get('floor')
    active_floor = floors.first()
    if floor_id:
        try:
            active_floor = floors.get(id=floor_id)
        except ParkingFloor.DoesNotExist:
            pass

    slots = active_floor.slots.all() if active_floor else facility.slots.all()

    # Review submission handling
    review_form = ReviewForm()
    if request.method == 'POST' and 'submit_review' in request.POST:
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to submit a review.")
            return redirect('login')
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.facility = facility
            review.user = request.user
            review.save()
            messages.success(request, "Thank you! Your verified review has been published.")
            return redirect('facility_detail', slug=facility.slug)

    context = {
        'facility': facility,
        'floors': floors,
        'active_floor': active_floor,
        'slots': slots,
        'reviews': reviews,
        'review_form': review_form,
        'is_favorited': is_favorited,
        'now_iso': timezone.now().strftime('%Y-%m-%dT%H:%M'),
        'later_iso': (timezone.now() + timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M'),
    }
    return render(request, 'facility_detail.html', context)


def booking_checkout_view(request):
    slot_id = request.GET.get('slot_id') or request.POST.get('slot_id')
    facility_slug = request.GET.get('facility') or request.POST.get('facility')
    
    slot = None
    facility = None
    if slot_id:
        slot = get_object_or_404(ParkingSlot, id=slot_id)
        facility = slot.facility
    elif facility_slug:
        facility = get_object_or_404(ParkingFacility, slug=facility_slug)
        slot = facility.slots.filter(status='available').first()
    else:
        messages.error(request, "Please select a parking location and slot first.")
        return redirect('facilities')

    # Date / Time setup
    start_str = request.GET.get('start_time') or request.POST.get('start_time')
    end_str = request.GET.get('end_time') or request.POST.get('end_time')
    
    now = timezone.now()
    default_start = now + timedelta(minutes=30)
    default_end = default_start + timedelta(hours=2)

    try:
        start_dt = datetime.fromisoformat(start_str) if start_str else default_start
        end_dt = datetime.fromisoformat(end_str) if end_str else default_end
    except (ValueError, TypeError):
        start_dt = default_start
        end_dt = default_end

    # Make aware if naive
    if timezone.is_naive(start_dt):
        start_dt = timezone.make_aware(start_dt)
    if timezone.is_naive(end_dt):
        end_dt = timezone.make_aware(end_dt)

    if start_dt >= end_dt:
        end_dt = start_dt + timedelta(hours=2)

    # Emergency Priority Dispatch Detection (Binary Min-Heap)
    if request.method == 'POST':
        is_emergency = request.POST.get('is_emergency') in ['1', 'true', 'True', True]
    else:
        is_emergency = (request.GET.get('is_emergency') in ['1', 'true', 'True', True] or 
                        bool(slot and slot.is_emergency_reserved))

    priority_tier = request.POST.get('priority_tier') or request.GET.get('priority_tier')
    if not priority_tier:
        if is_emergency:
            priority_tier = 'P1' if facility.is_hospital else 'P2'
        else:
            priority_tier = 'P3'

    emergency_type = request.POST.get('emergency_type') or request.GET.get('emergency_type') or ('ambulance' if priority_tier == 'P1' else 'emergency_car')

    quote = calculate_parking_quote(facility, slot, start_dt, end_dt, is_emergency=is_emergency, priority_tier=priority_tier)

    # Check loyalty discount availability
    user_points = 0
    can_redeem_loyalty = False
    discount_applied = Decimal('0.00')

    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        if profile and profile.loyalty_points >= 100:
            user_points = profile.loyalty_points
            can_redeem_loyalty = True

    if request.POST.get('use_loyalty') == '1' and can_redeem_loyalty:
        discount_applied = Decimal('5.00')
        quote['total_price'] = max(Decimal('1.00'), quote['total_price'] - discount_applied)

    if request.method == 'POST' and 'confirm_and_pay' in request.POST:
        guest_name = request.POST.get('guest_name', '').strip()
        guest_email = request.POST.get('guest_email', '').strip()
        guest_phone = request.POST.get('guest_phone', '').strip()
        vehicle_plate = request.POST.get('vehicle_plate', '').strip().upper()
        vehicle_model = request.POST.get('vehicle_model', '').strip()
        vehicle_type = request.POST.get('vehicle_type', slot.vehicle_type if slot else 'sedan')
        payment_method = request.POST.get('payment_method', 'Credit Card')

        # Document file for emergency verification
        doc_file = request.FILES.get('verification_document')

        # Validation 1: Emergency-reserved slot cannot be booked by regular non-emergency drivers
        if slot and slot.is_emergency_reserved and not is_emergency:
            messages.error(request, f"Bay {slot.slot_number} is strictly reserved for Emergency Priority Dispatch (Ambulances & Emergency Cars). Regular vehicles cannot reserve this slot.")
            return redirect('facility_detail', slug=facility.slug)

        # Validation 2: Airport Emergency Bay requires flight ticket / boarding pass upload at booking time
        if facility.is_airport and is_emergency and not doc_file:
            messages.error(request, "Airport Urgent Transit Bay requires flight ticket or boarding pass document upload.")
        elif not (guest_name and guest_email and vehicle_plate):
            messages.error(request, "Please provide full driver name, email, and vehicle registration number.")
        else:
            with transaction.atomic():
                # Lock slot for update to avoid race conditions!
                locked_slot = ParkingSlot.objects.select_for_update().get(id=slot.id)
                
                # Check for overlapping active bookings
                overlapping = Booking.objects.filter(
                    slot=locked_slot,
                    status__in=['confirmed', 'checked_in'],
                    start_time__lt=end_dt,
                    end_time__gt=start_dt
                ).exists()

                if overlapping:
                    messages.error(request, "Apologies! This slot was just reserved by another driver. Please choose another slot.")
                    return redirect('facility_detail', slug=facility.slug)

                # Determine Document Verification Status
                verification_status = 'none'
                doc_deadline = None
                if is_emergency:
                    if facility.is_airport:
                        verification_status = 'verified' if doc_file else 'rejected'
                    elif facility.is_hospital:
                        if doc_file:
                            verification_status = 'verified'
                            doc_deadline = None
                        else:
                            # Hospital 6-Hour Emergency Grace: user can upload within 6 hours!
                            verification_status = 'pending'
                            doc_deadline = timezone.now() + timedelta(hours=6)

                # Create booking record
                booking = Booking.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    guest_name=guest_name,
                    guest_email=guest_email,
                    guest_phone=guest_phone,
                    facility=facility,
                    floor=locked_slot.floor,
                    slot=locked_slot,
                    vehicle_plate=vehicle_plate,
                    vehicle_type=vehicle_type,
                    vehicle_model=vehicle_model,
                    start_time=start_dt,
                    end_time=end_dt,
                    duration_hours=quote['duration_hours'],
                    hourly_rate=quote['hourly_rate'],
                    base_price=quote['base_price'],
                    service_fee=quote['service_fee'],
                    tax_amount=quote['tax_amount'],
                    discount_amount=discount_applied,
                    total_price=quote['total_price'],
                    status='confirmed',
                    priority_tier=priority_tier,
                    is_emergency=is_emergency,
                    emergency_type=emergency_type,
                    verification_document=doc_file,
                    verification_status=verification_status,
                    document_deadline=doc_deadline,
                )

                # Execute Binary Min-Heap Priority Dispatch simulation
                heap_log = execute_emergency_priority_dispatch(
                    facility=facility,
                    slot=locked_slot,
                    vehicle_plate=vehicle_plate,
                    priority_tier=priority_tier,
                    emergency_type=emergency_type,
                    guest_name=guest_name,
                    reference_code=booking.reference_code
                )
                booking.min_heap_log = heap_log

                # Generate Real QR Code
                verify_url = request.build_absolute_uri(f"/verify-ticket/{booking.reference_code}/")
                qr_base64 = generate_qr_code_base64(verify_url)
                booking.qr_data = verify_url
                booking.qr_image_base64 = qr_base64
                booking.save()

                # Mark slot reserved
                locked_slot.status = 'occupied'
                locked_slot.save()

                # Create verified payment record
                txn_id = f"TXN_{timezone.now().strftime('%y%m%d%H%M')}_{booking.reference_code}"
                Payment.objects.create(
                    booking=booking,
                    transaction_id=txn_id,
                    amount=quote['total_price'],
                    currency='USD',
                    payment_method=payment_method,
                    status='successful',
                    provider='ParkEase Test Gateway (Verified)',
                )

                # Handle rewards
                if request.user.is_authenticated:
                    profile = getattr(request.user, 'profile', None)
                    if profile:
                        if discount_applied > 0:
                            profile.loyalty_points -= 100
                            Reward.objects.create(
                                user=request.user,
                                points=-100,
                                action='Redemption',
                                description=f'Redeemed $5 discount on booking {booking.reference_code}'
                            )
                        # Award 50 bonus points for booking!
                        profile.loyalty_points += 50
                        profile.save()
                        Reward.objects.create(
                            user=request.user,
                            points=50,
                            action='Booking Bonus',
                            description=f'Bonus earned for booking {booking.reference_code}'
                        )

                messages.success(request, f"Booking {booking.reference_code} confirmed! Your digital parking pass is ready.")
                return redirect('booking_confirmation', reference=booking.reference_code)

    context = {
        'facility': facility,
        'slot': slot,
        'start_dt': start_dt,
        'end_dt': end_dt,
        'start_iso': start_dt.strftime('%Y-%m-%dT%H:%M'),
        'end_iso': end_dt.strftime('%Y-%m-%dT%H:%M'),
        'quote': quote,
        'can_redeem_loyalty': can_redeem_loyalty,
        'user_points': user_points,
        'discount_applied': discount_applied,
        'is_emergency': is_emergency,
        'priority_tier': priority_tier,
        'emergency_type': emergency_type,
        'priority_config': PRIORITY_TIER_CONFIG.get(priority_tier, {}),
    }
    return render(request, 'booking_checkout.html', context)


def booking_confirmation_view(request, reference):
    booking = get_object_or_404(Booking, reference_code=reference)
    payment = getattr(booking, 'payment', None)
    penalty_payments = booking.penalty_payments.all()
    
    context = {
        'booking': booking,
        'payment': payment,
        'penalty_payments': penalty_payments,
        'has_penalty': booking.has_penalty,
        'total_outstanding_penalty': booking.total_outstanding_penalty,
        'is_owner': (request.user.is_authenticated and booking.user == request.user) or request.user.is_staff,
    }
    return render(request, 'booking_confirmation.html', context)


def booking_cancel_view(request, reference):
    booking = get_object_or_404(Booking, reference_code=reference)
    
    # Permission check: booking owner or staff
    if request.user.is_authenticated:
        if booking.user and booking.user != request.user and not request.user.is_staff:
            return HttpResponseForbidden("Unauthorized to cancel this booking.")
    
    if request.method == 'POST':
        reason = request.POST.get('reason', 'Driver requested cancellation')
        if not booking.can_cancel:
            messages.error(request, "This booking cannot be cancelled according to the policy (already started or completed).")
            return redirect('booking_confirmation', reference=reference)

        with transaction.atomic():
            booking.status = 'cancelled'
            booking.cancellation_reason = reason
            booking.cancelled_at = timezone.now()
            booking.save()

            # Release slot
            booking.slot.status = 'available'
            booking.slot.save()

            # Refund payment
            if hasattr(booking, 'payment'):
                booking.payment.status = 'refunded'
                booking.payment.save()

            messages.success(request, f"Booking {booking.reference_code} has been cancelled and full refund of ${booking.total_price} has been initiated.")
            if request.user.is_authenticated:
                return redirect('dashboard')
            return redirect('booking_confirmation', reference=reference)

    return redirect('booking_confirmation', reference=reference)


def booking_upload_document_view(request, reference):
    """
    Allows hospital emergency drivers to upload verification paperwork
    (admission card, prescription, emergency slip) within the 6-hour grace window.
    Halts ₹200/hr emergency penalty accumulation upon submission.
    """
    booking = get_object_or_404(Booking, reference_code=reference)

    if request.method == 'POST':
        doc_file = request.FILES.get('verification_document')
        if doc_file:
            booking.verification_document = doc_file
            booking.verification_status = 'submitted'
            booking.document_uploaded_at = timezone.now()
            booking.save(update_fields=['verification_document', 'verification_status', 'document_uploaded_at'])
            messages.success(request, f"Medical emergency paperwork for {booking.reference_code} submitted successfully! Your document grace verification is complete and hourly penalties have halted.")
        else:
            messages.error(request, "Please choose a document file (PDF, JPG, PNG) before submitting.")

    return redirect('booking_confirmation', reference=reference)


def booking_pay_penalty_view(request, reference):
    """
    Dedicated view for drivers to view itemized penalty / overdue charges
    (Hospital Document 6-hr Overdue @ ₹200/hr, Facility Overstay)
    and submit penalty payment online to clear their barrier exit lock.
    """
    booking = get_object_or_404(Booking, reference_code=reference)

    now = timezone.now()
    doc_penalty_info = calculate_hospital_document_penalty(booking, current_time=now)
    overstay_info = calculate_booking_overstay(booking, current_time=now)

    # Determine outstanding penalty amounts
    hospital_penalty_due = Decimal(str(doc_penalty_info['total_penalty'])) if doc_penalty_info['has_penalty'] else Decimal('0.00')
    overstay_penalty_due = Decimal(str(overstay_info['penalty_amount'])) if overstay_info['exceeded_grace'] else Decimal('0.00')

    # Retain recorded penalties if any
    if hospital_penalty_due == Decimal('0.00') and booking.emergency_penalty > Decimal('0.00') and not booking.penalty_settled:
        hospital_penalty_due = booking.emergency_penalty
    if overstay_penalty_due == Decimal('0.00') and booking.overstay_penalty > Decimal('0.00') and not booking.penalty_settled:
        overstay_penalty_due = booking.overstay_penalty

    total_calculated = hospital_penalty_due + overstay_penalty_due
    total_penalty_due = max(Decimal('0.00'), total_calculated - booking.penalty_paid)

    if request.method == 'POST':
        if total_penalty_due <= Decimal('0.00'):
            messages.info(request, "This booking has zero outstanding penalty balance.")
            return redirect('booking_confirmation', reference=booking.reference_code)

        payment_method = request.POST.get('payment_method', 'Credit/Debit Card (Instant Demo)')

        # Determine penalty type for payment record
        if hospital_penalty_due > 0 and overstay_penalty_due > 0:
            penalty_type = 'combined'
            desc = f"Settled ₹{hospital_penalty_due} hospital documentation overdue penalty and ₹{overstay_penalty_due} overstay penalty."
        elif hospital_penalty_due > 0:
            penalty_type = 'hospital_doc'
            desc = f"Settled ₹{hospital_penalty_due} hospital 6-hour paperwork overdue penalty (@ ₹200/hr)."
        else:
            penalty_type = 'overstay'
            desc = f"Settled ₹{overstay_penalty_due} overstay parking penalty."

        with transaction.atomic():
            txn_id = f"PEN_{now.strftime('%y%m%d%H%M')}_{booking.reference_code}"
            penalty_payment = PenaltyPayment.objects.create(
                booking=booking,
                penalty_type=penalty_type,
                transaction_id=txn_id,
                amount=total_penalty_due,
                currency='INR',
                payment_method=payment_method,
                status='successful',
                receipt_note=desc,
            )

            # Settle booking penalties
            booking.penalty_paid += total_penalty_due
            booking.penalty_settled = True
            booking.penalty_settled_at = now
            booking.emergency_penalty = Decimal('0.00')
            booking.overstay_penalty = Decimal('0.00')
            if booking.verification_status == 'pending':
                booking.verification_status = 'verified'
            booking.save()

            messages.success(
                request,
                f"Penalty payment of ₹{total_penalty_due:.2f} received successfully! "
                f"Transaction ID: {penalty_payment.transaction_id}. Your parking barrier exit clearance is now active."
            )
            return redirect('booking_confirmation', reference=booking.reference_code)

    context = {
        'booking': booking,
        'doc_penalty_info': doc_penalty_info,
        'overstay_info': overstay_info,
        'hospital_penalty_due': hospital_penalty_due,
        'overstay_penalty_due': overstay_penalty_due,
        'total_penalty_due': total_penalty_due,
        'currency_symbol': '₹',
    }
    return render(request, 'booking_pay_penalty.html', context)


def verify_ticket_view(request, reference=None):
    ref = reference or request.GET.get('reference', '').strip()
    booking = None
    error_msg = None

    if ref:
        # If QR data contains a full URL, extract the booking reference code
        if '/verify-ticket/' in ref.lower():
            parts = [p.strip().upper() for p in ref.rstrip('/').split('/') if p.strip()]
            ref = parts[-1]
        else:
            ref = ref.upper()
        
        try:
            booking = Booking.objects.select_related('facility', 'slot', 'payment', 'user', 'floor').get(reference_code=ref)
        except Booking.DoesNotExist:
            error_msg = f"No booking found with reference code '{ref}'. Please check and try again."

    overstay_info = calculate_booking_overstay(booking) if booking else None
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1'

    # Staff Gate Check-in / Check-out actions
    if request.method == 'POST' and booking and is_staff_or_admin(request.user):
        action = request.POST.get('gate_action')
        if action == 'check_in':
            booking.status = 'checked_in'
            booking.checked_in_at = timezone.now()
            booking.save()
            msg = f"Vehicle {booking.vehicle_plate} verified & checked in! Gate barrier opened."
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': msg,
                    'action': 'check_in',
                    'new_status': booking.status,
                    'new_status_display': booking.get_status_display(),
                    'timestamp': booking.checked_in_at.strftime("%I:%M %p"),
                })
            messages.success(request, msg)
        elif action == 'complete':
            booking.status = 'completed'
            booking.checked_out_at = timezone.now()
            booking.save()
            booking.slot.status = 'available'
            booking.slot.save()
            
            overstay_note = ""
            if overstay_info and overstay_info['exceeded_grace']:
                overstay_note = f" (Overstay: {overstay_info['overstay_minutes']} mins, penalty settled: ₹{overstay_info['penalty_amount']:.2f})"
            msg = f"Parking session completed. Slot {booking.slot.slot_number} released to available pool.{overstay_note}"
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': msg,
                    'action': 'complete',
                    'new_status': booking.status,
                    'new_status_display': booking.get_status_display(),
                    'timestamp': booking.checked_out_at.strftime("%I:%M %p"),
                    'overstay_info': overstay_info,
                })
            messages.success(request, msg)
        return redirect('verify_ticket_ref', reference=booking.reference_code)

    # Return AJAX JSON for QR scanner real-time lookup
    if is_ajax:
        if not booking:
            return JsonResponse({'success': False, 'error': error_msg or 'No pass reference found'}, status=404)
        return JsonResponse({
            'success': True,
            'reference': booking.reference_code,
            'status': booking.status,
            'status_display': booking.get_status_display(),
            'guest_name': booking.guest_name,
            'guest_phone': booking.guest_phone,
            'vehicle_plate': booking.vehicle_plate,
            'vehicle_type': str(booking.get_vehicle_type_display),
            'vehicle_model': booking.vehicle_model or '',
            'facility_name': booking.facility.name,
            'slot_number': booking.slot.slot_number,
            'floor_name': booking.floor.floor_name if booking.floor else 'Ground Deck',
            'start_time': booking.start_time.strftime("%b %d, %I:%M %p"),
            'end_time': booking.end_time.strftime("%b %d, %I:%M %p"),
            'amount': str(booking.total_price),
            'currency': booking.facility.currency or '₹',
            'checked_in_at': booking.checked_in_at.strftime("%I:%M %p") if booking.checked_in_at else None,
            'checked_out_at': booking.checked_out_at.strftime("%I:%M %p") if booking.checked_out_at else None,
            'is_staff': is_staff_or_admin(request.user),
            'overstay_info': overstay_info,
        })

    context = {
        'reference': ref,
        'booking': booking,
        'overstay_info': overstay_info,
        'error_msg': error_msg,
        'is_staff': is_staff_or_admin(request.user),
    }
    return render(request, 'verify_ticket.html', context)


def toggle_favorite_view(request, facility_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Authentication required'}, status=401)
    
    facility = get_object_or_404(ParkingFacility, id=facility_id)
    fav, created = Favorite.objects.get_or_create(user=request.user, facility=facility)
    if not created:
        fav.delete()
        is_fav = False
    else:
        is_fav = True
    return JsonResponse({'success': True, 'favorited': is_fav})


# --- USER DASHBOARD ---

@login_required
def dashboard_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    bookings = Booking.objects.filter(user=request.user).select_related('facility', 'slot', 'payment')
    active_bookings = bookings.filter(status__in=['confirmed', 'checked_in'])
    completed_bookings = bookings.filter(status='completed')
    cancelled_bookings = bookings.filter(status='cancelled')
    
    favorites = Favorite.objects.filter(user=request.user).select_related('facility')
    rewards = Reward.objects.filter(user=request.user)
    
    total_spent = bookings.filter(status__in=['confirmed', 'checked_in', 'completed']).aggregate(Sum('total_price'))['total_price__sum'] or Decimal('0.00')

    # Detect any active penalty on active or recent bookings
    active_penalties_count = sum(1 for b in active_bookings if b.has_penalty)
    total_penalty_due = sum((b.total_outstanding_penalty for b in active_bookings), Decimal('0.00'))

    # Profile update
    if request.method == 'POST' and 'update_profile' in request.POST:
        profile.phone = request.POST.get('phone', profile.phone)
        profile.vehicle_plate = request.POST.get('vehicle_plate', profile.vehicle_plate).upper()
        profile.vehicle_model = request.POST.get('vehicle_model', profile.vehicle_model)
        profile.vehicle_type = request.POST.get('vehicle_type', profile.vehicle_type)
        profile.save()
        
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.save()
        messages.success(request, "Your profile and default vehicle details have been updated.")
        return redirect('dashboard')

    context = {
        'profile': profile,
        'active_bookings': active_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'favorites': favorites,
        'rewards': rewards,
        'total_spent': total_spent,
        'active_penalties_count': active_penalties_count,
        'total_penalty_due': total_penalty_due,
    }
    return render(request, 'dashboard.html', context)


# --- ADMIN DASHBOARD & FACILITY MANAGEMENT ---

def handle_facility_images(request, form, facility):
    """
    Handles uploaded hero image files, web URLs, and multiple gallery place photos.
    """
    # 1. Main Hero Image File Upload
    hero_file = request.FILES.get('image_file')
    if hero_file:
        clean_name = re.sub(r'[^a-zA-Z0-9_\.-]', '_', hero_file.name)
        file_path = default_storage.save(f"facilities/{facility.slug}_{clean_name}", hero_file)
        facility.image_url = f"{settings.MEDIA_URL}{file_path}"
    elif not facility.image_url and form.cleaned_data.get('image_url'):
        facility.image_url = form.cleaned_data.get('image_url')

    # Default fallback placeholder if no image provided
    if not facility.image_url:
        facility.image_url = "https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80"

    # 2. Gallery Images (Multiple place photos)
    gallery = list(facility.gallery_images or [])
    
    # Process multiple photo file uploads
    gallery_files = request.FILES.getlist('gallery_files')
    for idx, g_file in enumerate(gallery_files):
        clean_g_name = re.sub(r'[^a-zA-Z0-9_\.-]', '_', g_file.name)
        g_path = default_storage.save(f"facilities/{facility.slug}_gallery_{idx}_{clean_g_name}", g_file)
        gallery.append(f"{settings.MEDIA_URL}{g_path}")

    # Process additional image URLs from textarea
    urls_raw = form.cleaned_data.get('gallery_urls', '')
    if urls_raw:
        urls = [u.strip() for u in urls_raw.replace(',', '\n').split('\n') if u.strip().startswith('http')]
        for u in urls:
            if u not in gallery:
                gallery.append(u)

    facility.gallery_images = gallery


@admin_required
def admin_dashboard_view(request):
    facilities = ParkingFacility.objects.all().annotate(slot_count=Count('slots')).order_by('-is_featured', 'name')
    total_facilities = facilities.count()
    total_slots = ParkingSlot.objects.count()
    occupied_slots = ParkingSlot.objects.filter(status='occupied').count()
    occupancy_rate = int((occupied_slots / total_slots * 100)) if total_slots else 0
    
    total_revenue = Payment.objects.filter(status='successful').aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
    all_bookings = Booking.objects.select_related('facility', 'slot', 'user').order_by('-created_at')[:20]
    inquiries = ContactMessage.objects.filter(is_resolved=False)[:10]

    facility_form = FacilityAdminForm()
    if request.method == 'POST' and 'create_facility' in request.POST:
        facility_form = FacilityAdminForm(request.POST, request.FILES)
        if facility_form.is_valid():
            new_facility = facility_form.save(commit=False)
            
            # Process amenities
            amenities_raw = facility_form.cleaned_data.get('amenities_text', '')
            if amenities_raw:
                new_facility.amenities = [a.strip() for a in amenities_raw.split(',') if a.strip()]
            else:
                new_facility.amenities = ["Covered Parking", "24/7 CCTV", "Fast EV Charging"]

            # Save uploaded photos & details
            handle_facility_images(request, facility_form, new_facility)
            new_facility.save()

            # Dynamic floor & slot provisioning
            floors_count = facility_form.cleaned_data.get('floors_count') or 2
            slots_per_floor = facility_form.cleaned_data.get('slots_per_floor') or 8

            for f_num in range(1, floors_count + 1):
                deck_letter = chr(64 + f_num) # A, B, C...
                floor = ParkingFloor.objects.create(
                    facility=new_facility,
                    floor_name=f"Deck {deck_letter} - Level P{f_num}",
                    floor_number=f_num
                )
                for s_num in range(1, slots_per_floor + 1):
                    is_ev = (s_num <= 2 and new_facility.ev_charging_available)
                    v_type = 'ev' if is_ev else ('suv' if s_num % 3 == 0 else 'sedan')
                    ParkingSlot.objects.create(
                        facility=new_facility,
                        floor=floor,
                        slot_number=f"{deck_letter}-{s_num:02d}",
                        vehicle_type=v_type,
                        has_ev_charger=is_ev,
                        status='available'
                    )

            # Synchronize into SQL script file automatically!
            sync_facilities_to_sql()

            messages.success(
                request,
                f"Facility '{new_facility.name}' registered with {floors_count * slots_per_floor} bays, photos stored, and automatically exported to SQL file!"
            )
            return redirect('admin_dashboard')
        else:
            error_msgs = []
            for field, errs in facility_form.errors.items():
                label = facility_form.fields.get(field) and facility_form.fields[field].label or field.replace('_', ' ').capitalize()
                error_msgs.append(f"{label}: {', '.join(errs)}")
            messages.error(request, f"Could not create facility. Please check the red alert box below: {'; '.join(error_msgs)}")

    context = {
        'facilities': facilities,
        'total_facilities': total_facilities,
        'total_slots': total_slots,
        'occupied_slots': occupied_slots,
        'occupancy_rate': occupancy_rate,
        'total_revenue': total_revenue,
        'all_bookings': all_bookings,
        'inquiries': inquiries,
        'facility_form': facility_form,
    }
    return render(request, 'admin_dashboard.html', context)


@admin_required
def admin_facility_edit_view(request, facility_id):
    """
    Rewrite / Edit an existing parking facility.
    Allows changing photos, description, prices, coordinates, amenities, and status.
    Automatically saves changes to the SQL export file.
    """
    facility = get_object_or_404(ParkingFacility, id=facility_id)

    if request.method == 'POST':
        form = FacilityAdminForm(request.POST, request.FILES, instance=facility)
        if form.is_valid():
            updated_facility = form.save(commit=False)
            
            # Amenities
            amenities_raw = form.cleaned_data.get('amenities_text', '')
            if amenities_raw:
                updated_facility.amenities = [a.strip() for a in amenities_raw.split(',') if a.strip()]
            else:
                updated_facility.amenities = []

            # Place photos
            handle_facility_images(request, form, updated_facility)
            updated_facility.save()

            # Synchronize to SQL file automatically!
            sync_facilities_to_sql()

            messages.success(
                request,
                f"Facility '{updated_facility.name}' rewritten and updated successfully! Changes saved to SQL file."
            )
            return redirect('admin_dashboard')
        else:
            error_msgs = []
            for field, errs in form.errors.items():
                label = form.fields.get(field) and form.fields[field].label or field.replace('_', ' ').capitalize()
                error_msgs.append(f"{label}: {', '.join(errs)}")
            messages.error(request, f"Could not rewrite facility. Please check the red alert box below: {'; '.join(error_msgs)}")
    else:
        form = FacilityAdminForm(instance=facility)

    context = {
        'facility': facility,
        'form': form,
    }
    return render(request, 'admin_facility_edit.html', context)


@admin_required
def admin_facility_toggle_status_view(request, facility_id):
    """
    Quick toggle to activate or deactivate a facility.
    """
    facility = get_object_or_404(ParkingFacility, id=facility_id)
    facility.is_active = not facility.is_active
    facility.save()
    sync_facilities_to_sql()
    state = "activated" if facility.is_active else "deactivated"
    messages.success(request, f"Facility '{facility.name}' has been {state} and synced to SQL.")
    return redirect('admin_dashboard')


@admin_required
def admin_sql_export_view(request):
    """
    Download the generated SQL script containing all facility definitions.
    """
    sql_path, _ = sync_facilities_to_sql()
    with open(sql_path, 'r', encoding='utf-8') as f:
        content = f.read()
    response = HttpResponse(content, content_type='application/sql')
    response['Content-Disposition'] = 'attachment; filename="parkease_facilities_export.sql"'
    return response


@admin_required
def admin_sql_sync_now_view(request):
    """
    Explicitly triggers full database synchronization to SQL export file.
    """
    sync_facilities_to_sql()
    messages.success(request, "All parking facilities and images have been re-synchronized into 'parkease_facilities_export.sql'!")
    return redirect('admin_dashboard')



# --- INFORMATION PAGES ---

def about_view(request):
    return render(request, 'about.html')


def contact_view(request):
    form = ContactForm()
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your message has been received. Our concierge support team will reach out within 2 hours.")
            return redirect('contact')
    return render(request, 'contact.html', {'form': form})


# --- AUTHENTICATION ---

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = UserRegistrationForm()
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            UserProfile.objects.create(
                user=user,
                phone=form.cleaned_data.get('phone', ''),
                vehicle_plate=form.cleaned_data.get('vehicle_plate', '').upper(),
                vehicle_model=form.cleaned_data.get('vehicle_model', ''),
                loyalty_points=100,
            )
            Reward.objects.create(
                user=user,
                points=100,
                action='Welcome Bonus',
                description='New Member Welcome Bonus'
            )

            login(request, user)
            messages.success(request, f"Welcome to ParkEase, {user.first_name or user.username}! 100 loyalty points have been credited to your account.")
            return redirect('dashboard')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    """Customer & Driver Portal Login."""
    if request.user.is_authenticated:
        if is_staff_or_admin(request.user):
            return redirect('admin_dashboard')
        return redirect('dashboard')

    # Instant demo login shortcut for customer
    demo_role = request.GET.get('demo')
    if demo_role == 'customer':
        cust_user = User.objects.filter(username='alex_driver').first()
        if cust_user:
            login(request, cust_user)
            messages.success(request, "Welcome to your Driver Dashboard, Arjun Verma!")
            return redirect('dashboard')

    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username_or_email, password=password)
        if user is None and '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if user is not None:
            login(request, user)
            if is_staff_or_admin(user):
                messages.info(request, "Staff credentials recognized. Entering Operations Console.")
                return redirect('admin_dashboard')
            next_url = request.GET.get('next', 'dashboard')
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username/email or password.")

    return render(request, 'login.html')


def admin_login_view(request):
    """Exclusive, Secure Portal Login for Staff and Administrators Only."""
    if request.user.is_authenticated:
        if is_staff_or_admin(request.user):
            return redirect('admin_dashboard')
        else:
            # User is a regular customer trying to view admin login
            messages.error(request, "Access Restricted: You are currently signed in as a Customer. Please sign in with administrator credentials.")
            return render(request, '403.html', status=403)

    # 1-Click Fast Admin Demo Authentication
    if request.GET.get('demo') == 'admin':
        admin_user = User.objects.filter(is_superuser=True).first()
        if admin_user:
            login(request, admin_user)
            messages.success(request, "Security Cleared: Authenticated as Executive Administrator (Rajesh Sharma).")
            return redirect('admin_dashboard')

    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username_or_email, password=password)
        if user is None and '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if user is not None:
            # Strict role validation
            if is_staff_or_admin(user):
                login(request, user)
                next_url = request.GET.get('next', 'admin_dashboard')
                messages.success(request, f"Welcome to Executive Operations Console, {user.first_name or user.username}!")
                return redirect(next_url)
            else:
                messages.error(request, "ACCESS FORBIDDEN: This account is a Driver / Customer account and does not have administrative rights to this console.")
        else:
            messages.error(request, "Invalid administrator username or security key.")

    return render(request, 'admin_login.html')


def admin_logout_view(request):
    logout(request)
    messages.info(request, "Administrator session terminated safely.")
    return redirect('admin_login')


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out safely.")
    return redirect('home')


# --- SMART AUTOMATIONS & CONVERSATIONAL AI ---

def ai_assistant_api_view(request):
    """
    JSON API endpoint for the ParkEase Conversational AI Copilot.
    Handles user prompts, semantic parsing, booking tracking, and facility lookups.
    """
    message = ""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '').strip()
        except (json.JSONDecodeError, AttributeError):
            message = request.POST.get('message', '').strip()
    else:
        message = request.GET.get('message', '').strip() or request.GET.get('q', '').strip()

    copilot = ParkEaseAICopilot()
    result = copilot.process_message(message, user=request.user)
    return JsonResponse(result)


@admin_required
def admin_automations_view(request):
    """
    Executive Console for Smart Operations & Background Automations.
    Displays live no-show release queues, overstay incidents, and system health.
    """
    now = timezone.now()
    cutoff_20m = now - timedelta(minutes=20)

    # Active monitoring metrics
    no_show_candidates = Booking.objects.filter(
        status='confirmed',
        checked_in_at__isnull=True,
        start_time__lt=cutoff_20m
    ).select_related('facility', 'slot').order_by('start_time')

    overstay_active_vehicles = Booking.objects.filter(
        status='checked_in',
        end_time__lt=now
    ).select_related('facility', 'slot').order_by('end_time')

    total_facilities = ParkingFacility.objects.count()
    total_slots = ParkingSlot.objects.count()
    occupied_slots = ParkingSlot.objects.filter(status='occupied').count()
    available_slots = ParkingSlot.objects.filter(status='available').count()

    # Calculate active overstay details for table
    overstay_list = []
    for b in overstay_active_vehicles:
        info = calculate_booking_overstay(b, current_time=now)
        overstay_list.append({
            'booking': b,
            'overstay_info': info,
        })

    # Hospital Emergency Paperwork Audit Queue (₹200/hr Grace & Penalty Monitor)
    hospital_emergency_bookings = Booking.objects.filter(
        facility__facility_type='hospital',
        is_emergency=True
    ).select_related('facility', 'slot').order_by('-created_at')[:25]

    hospital_doc_list = []
    for b in hospital_emergency_bookings:
        penalty_info = calculate_hospital_document_penalty(b, current_time=now)
        hospital_doc_list.append({
            'booking': b,
            'penalty_info': penalty_info,
        })

    context = {
        'now': now,
        'no_show_candidates': no_show_candidates,
        'overstay_list': overstay_list,
        'hospital_doc_list': hospital_doc_list,
        'total_facilities': total_facilities,
        'total_slots': total_slots,
        'occupied_slots': occupied_slots,
        'available_slots': available_slots,
    }
    return render(request, 'admin_automations.html', context)


@admin_required
def admin_verify_document_view(request, reference):
    """Admin action to approve/verify hospital or airport emergency verification paperwork."""
    booking = get_object_or_404(Booking, reference_code=reference)
    booking.verification_status = 'verified'
    booking.emergency_penalty = Decimal('0.00')
    booking.save(update_fields=['verification_status', 'emergency_penalty'])
    messages.success(request, f"Emergency document for booking {booking.reference_code} has been approved and verified!")
    return redirect('admin_automations')


@admin_required
def admin_automations_run_view(request):
    """
    Manually triggers the Smart Operations Automation Engine via 1-click button.
    Supports both AJAX JSON responses and standard browser redirects.
    """
    grace_minutes = int(request.GET.get('grace', 20))
    result = run_system_automations(no_show_grace_minutes=grace_minutes)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1':
        return JsonResponse(result)

    summary = result['summary']
    msg = (
        f"Smart Automations Cycle Executed: {summary['no_shows_released']} no-show bays released, "
        f"{summary['overstays_flagged']} overstay vehicles flagged, {summary['slots_recovered']} slots self-healed."
    )
    messages.success(request, msg)
    return redirect('admin_automations')

