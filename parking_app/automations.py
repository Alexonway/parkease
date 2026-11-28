"""
ParkEase Smart Automations Engine (Backend & Operational)
Provides autonomous, scheduled background routines:
1. No-Show Auto-Release: Releases bays held by drivers who never arrive within grace period.
2. Overstay Fine & Penalty Calculator: Flags vehicles exceeding valid window at exit.
3. Bay State Self-Healing: Syncs physical slot state with active reservations to eliminate orphan locks.
"""

import math
from datetime import timedelta
from django.utils import timezone
from django.db import transaction
from .models import Booking, ParkingSlot, ParkingFacility
from .sql_sync import sync_facilities_to_sql

# Standard Operational Thresholds
DEFAULT_NO_SHOW_GRACE_MINUTES = 20
DEFAULT_OVERSTAY_GRACE_MINUTES = 10
DEFAULT_OVERSTAY_HOURLY_PENALTY_MULTIPLIER = 1.5
DEFAULT_HOSPITAL_DOC_GRACE_HOURS = 6
DEFAULT_HOSPITAL_DOC_HOURLY_PENALTY = 200 # ₹200 per hour past 6-hour hospital paperwork grace window


def calculate_hospital_document_penalty(booking, current_time=None):
    """
    Computes hospital emergency document verification penalty:
    If a hospital emergency reservation was fast-tracked with 'upload later' (6-hr grace),
    and user fails to upload within 6 hours, penalty of ₹200/hr is levied for every overdue hour.
    """
    now = current_time or timezone.now()
    if booking.penalty_settled or not (booking.is_emergency and booking.verification_status == 'pending' and booking.document_deadline):
        return {
            'has_penalty': False,
            'overdue_hours': 0,
            'hourly_rate': DEFAULT_HOSPITAL_DOC_HOURLY_PENALTY,
            'total_penalty': 0.0,
            'deadline_passed': False,
            'settled': getattr(booking, 'penalty_settled', False),
        }

    if now <= booking.document_deadline:
        time_left_seconds = (booking.document_deadline - now).total_seconds()
        hours_left = round(time_left_seconds / 3600.0, 1)
        return {
            'has_penalty': False,
            'overdue_hours': 0,
            'hours_left': hours_left,
            'hourly_rate': DEFAULT_HOSPITAL_DOC_HOURLY_PENALTY,
            'total_penalty': 0.0,
            'deadline_passed': False,
        }

    overdue_seconds = (now - booking.document_deadline).total_seconds()
    overdue_hours = max(1, math.ceil(overdue_seconds / 3600.0))
    total_penalty = round(overdue_hours * DEFAULT_HOSPITAL_DOC_HOURLY_PENALTY, 2)

    return {
        'has_penalty': True,
        'overdue_hours': overdue_hours,
        'hourly_rate': DEFAULT_HOSPITAL_DOC_HOURLY_PENALTY,
        'total_penalty': total_penalty,
        'deadline_passed': True,
    }


def calculate_booking_overstay(booking, current_time=None):
    """
    Computes overstay duration and penalty charges for a booking.
    Returns:
        dict: {
            'has_overstay': bool,
            'overstay_minutes': int,
            'overstay_hours': int,
            'grace_period_minutes': int,
            'exceeded_grace': bool,
            'penalty_rate_per_hour': Decimal,
            'penalty_amount': Decimal,
            'is_settled': bool,
        }
    """
    now = current_time or timezone.now()
    end_time = booking.end_time

    penalty_rate = round(float(booking.hourly_rate) * DEFAULT_OVERSTAY_HOURLY_PENALTY_MULTIPLIER, 2)
    if getattr(booking, 'penalty_settled', False):
        return {
            'has_overstay': False,
            'overstay_minutes': 0,
            'overstay_hours': 0,
            'grace_period_minutes': DEFAULT_OVERSTAY_GRACE_MINUTES,
            'exceeded_grace': False,
            'penalty_rate_per_hour': penalty_rate,
            'penalty_amount': 0.0,
            'settled': True,
        }

    if now <= end_time:
        return {
            'has_overstay': False,
            'overstay_minutes': 0,
            'overstay_hours': 0,
            'grace_period_minutes': DEFAULT_OVERSTAY_GRACE_MINUTES,
            'exceeded_grace': False,
            'penalty_rate_per_hour': penalty_rate,
            'penalty_amount': 0.0,
        }

    overstay_seconds = (now - end_time).total_seconds()
    overstay_minutes = int(overstay_seconds // 60)
    exceeded_grace = overstay_minutes > DEFAULT_OVERSTAY_GRACE_MINUTES

    # If overstay exceeds grace, bill by the hour (rounded up)
    penalty_hours = math.ceil(overstay_minutes / 60.0) if exceeded_grace else 0
    penalty_amount = round(penalty_hours * penalty_rate, 2)


    return {
        'has_overstay': True,
        'overstay_minutes': overstay_minutes,
        'overstay_hours': penalty_hours,
        'grace_period_minutes': DEFAULT_OVERSTAY_GRACE_MINUTES,
        'exceeded_grace': exceeded_grace,
        'penalty_rate_per_hour': penalty_rate,
        'penalty_amount': penalty_amount,
    }


def run_system_automations(no_show_grace_minutes=DEFAULT_NO_SHOW_GRACE_MINUTES):
    """
    Executes the full automated operations lifecycle.
    Can be run via cron, Celery, management command, or 1-click admin trigger.
    """
    now = timezone.now()
    audit_logs = []
    
    no_shows_released = 0
    overstays_flagged = 0
    slots_recovered = 0

    # -------------------------------------------------------------
    # 1. NO-SHOW AUTO-RELEASE ROUTINE
    # -------------------------------------------------------------
    # Drivers who reserved, paid, but never checked in after (start_time + grace_period)
    cutoff_time = now - timedelta(minutes=no_show_grace_minutes)
    expired_reservations = Booking.objects.filter(
        status='confirmed',
        checked_in_at__isnull=True,
        start_time__lt=cutoff_time
    ).select_related('slot', 'facility')

    for booking in expired_reservations:
        with transaction.atomic():
            booking.status = 'cancelled'
            booking.cancellation_reason = f"Automated No-Show Release (Exceeded {no_show_grace_minutes}-min arrival grace window)"
            booking.cancelled_at = now
            booking.save()

            # Free the held slot
            slot = booking.slot
            slot.status = 'available'
            slot.save()

            no_shows_released += 1
            audit_logs.append({
                'type': 'no_show_release',
                'reference': booking.reference_code,
                'plate': booking.vehicle_plate,
                'facility': booking.facility.name,
                'slot': slot.slot_number,
                'message': f"Auto-released bay {slot.slot_number} after driver missed {booking.start_time.strftime('%I:%M %p')} entry window.",
                'timestamp': now.strftime("%I:%M:%S %p"),
            })

    # -------------------------------------------------------------
    # 2. OVERSTAY VEHICLE SCANNER
    # -------------------------------------------------------------
    # Active vehicles currently in garage exceeding scheduled end_time
    active_parked_vehicles = Booking.objects.filter(
        status='checked_in',
        end_time__lt=now
    ).select_related('facility', 'slot')

    for booking in active_parked_vehicles:
        overstay_info = calculate_booking_overstay(booking, current_time=now)
        if overstay_info['exceeded_grace']:
            overstays_flagged += 1
            audit_logs.append({
                'type': 'overstay_flagged',
                'reference': booking.reference_code,
                'plate': booking.vehicle_plate,
                'facility': booking.facility.name,
                'slot': booking.slot.slot_number,
                'message': f"Overstay of {overstay_info['overstay_minutes']} mins detected. Accrued penalty: ₹{overstay_info['penalty_amount']:.2f}.",
                'timestamp': now.strftime("%I:%M:%S %p"),
            })

    # -------------------------------------------------------------
    # 3. SLOT INTEGRITY SELF-HEALING ROUTINE
    # -------------------------------------------------------------
    # Cross-checks slots marked 'occupied' with no corresponding active booking
    all_occupied_slots = ParkingSlot.objects.filter(status='occupied')
    for slot in all_occupied_slots:
        has_active_booking = Booking.objects.filter(
            slot=slot,
            status__in=['confirmed', 'checked_in']
        ).exists()

        if not has_active_booking:
            slot.status = 'available'
            slot.save()
            slots_recovered += 1
            audit_logs.append({
                'type': 'slot_recovered',
                'reference': 'SYSTEM_HEAL',
                'plate': 'N/A',
                'facility': slot.facility.name,
                'slot': slot.slot_number,
                'message': f"Self-healed orphan slot {slot.slot_number} back to available pool.",
                'timestamp': now.strftime("%I:%M:%S %p"),
            })

    # -------------------------------------------------------------
    # 4. HOSPITAL EMERGENCY DOCUMENT PENALTY AUDIT (₹200/hr past 6-hr grace)
    # -------------------------------------------------------------
    emergency_penalties_flagged = 0
    pending_emergency_bookings = Booking.objects.filter(
        is_emergency=True,
        verification_status='pending',
        penalty_settled=False,
        document_deadline__isnull=False,
        document_deadline__lt=now
    ).select_related('facility')

    for booking in pending_emergency_bookings:
        doc_penalty = calculate_hospital_document_penalty(booking, current_time=now)
        if doc_penalty['has_penalty']:
            booking.emergency_penalty = doc_penalty['total_penalty']
            booking.save(update_fields=['emergency_penalty'])
            emergency_penalties_flagged += 1
            audit_logs.append({
                'type': 'emergency_doc_penalty',
                'reference': booking.reference_code,
                'plate': booking.vehicle_plate,
                'facility': booking.facility.name,
                'slot': booking.slot.slot_number if booking.slot else 'N/A',
                'message': f"Hospital paperwork overdue by {doc_penalty['overdue_hours']} hrs (past 6-hr grace). ₹{doc_penalty['total_penalty']:.2f} penalty applied (@ ₹200/hr).",
                'timestamp': now.strftime("%I:%M:%S %p"),
            })

    # Sync state to SQL export
    sync_facilities_to_sql()

    return {
        'success': True,
        'executed_at': now.strftime("%Y-%m-%d %I:%M:%S %p"),
        'summary': {
            'no_shows_released': no_shows_released,
            'overstays_flagged': overstays_flagged,
            'slots_recovered': slots_recovered,
            'emergency_penalties_flagged': emergency_penalties_flagged,
            'total_actions': no_shows_released + overstays_flagged + slots_recovered + emergency_penalties_flagged,
        },
        'audit_logs': audit_logs,
    }
