import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from parking_app.models import (
    ParkingFacility, ParkingFloor, ParkingSlot, Booking, Payment, PenaltyPayment, UserProfile, ContactMessage
)
from parking_app.utils import calculate_parking_quote, generate_qr_code_base64
from parking_app.dsa_min_heap import (
    BinaryMinHeapPriorityQueue, EmergencyRequest, execute_emergency_priority_dispatch
)
from parking_app.automations import (
    calculate_hospital_document_penalty, calculate_booking_overstay, run_system_automations
)
from django.core.files.uploadedfile import SimpleUploadedFile

class ParkingSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create Facility
        self.facility = ParkingFacility.objects.create(
            name="Test Indian MLCP Hub",
            slug="test-indian-mlcp",
            address="100 Barakhamba Road",
            city="New Delhi (Delhi)",
            hourly_rate=Decimal("50.00"),
            daily_rate=Decimal("300.00"),
            ev_charging_available=True,
            is_active=True,
        )

        self.floor = ParkingFloor.objects.create(
            facility=self.facility,
            floor_name="Ground P1",
            floor_number=1,
        )

        self.slot = ParkingSlot.objects.create(
            facility=self.facility,
            floor=self.floor,
            slot_number="A-01",
            vehicle_type="ev",
            has_ev_charger=True,
            status="available",
            price_multiplier=Decimal("1.00"),
        )

        self.user = User.objects.create_user(
            username="testdriver",
            email="driver@example.com",
            password="TestPassword123!"
        )
        self.profile = UserProfile.objects.create(user=self.user, role="customer")

        self.admin = User.objects.create_superuser(
            username="adminuser",
            email="admin@example.com",
            password="AdminPassword123!"
        )
        self.admin_profile = UserProfile.objects.create(user=self.admin, role="admin")

    def test_quote_calculation(self):
        start = timezone.now()
        end = start + timedelta(hours=3)
        quote = calculate_parking_quote(self.facility, self.slot, start, end)
        
        # 3 hours * 50 = 150 base + 1.50 service fee + 8% tax (12.12) = 163.62
        self.assertEqual(quote['duration_hours'], 3.0)
        self.assertEqual(quote['base_price'], Decimal('150.00'))
        self.assertEqual(quote['service_fee'], Decimal('1.50'))
        self.assertEqual(quote['total_price'], Decimal('163.62'))

    def test_qr_generation(self):
        qr_data = "http://127.0.0.1:8000/verify-ticket/PK-999999/"
        qr_base64 = generate_qr_code_base64(qr_data)
        self.assertTrue(qr_base64.startswith("data:image/png;base64,"))

    def test_public_views_accessible(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/parking/').status_code, 200)
        self.assertEqual(self.client.get(f'/parking/{self.facility.slug}/').status_code, 200)
        self.assertEqual(self.client.get('/about/').status_code, 200)
        self.assertEqual(self.client.get('/contact/').status_code, 200)

    def test_booking_checkout_flow(self):
        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=3)

        post_data = {
            'confirm_and_pay': '1',
            'slot_id': self.slot.id,
            'start_time': start.isoformat(),
            'end_time': end.isoformat(),
            'guest_name': 'Arjun Verma',
            'guest_email': 'arjun@example.in',
            'guest_phone': '+91 98765 43210',
            'vehicle_plate': 'DL-01-CZ-7842',
            'vehicle_model': 'Tata Nexon EV Max',
            'payment_method': 'Credit Card',
        }

        response = self.client.post('/book/', post_data)
        self.assertEqual(response.status_code, 302)

        booking = Booking.objects.get(vehicle_plate='DL-01-CZ-7842')
        self.assertEqual(booking.guest_name, 'Arjun Verma')
        self.assertEqual(booking.status, 'confirmed')
        self.assertTrue(hasattr(booking, 'payment'))
        self.assertEqual(booking.payment.status, 'successful')

        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, 'occupied')

        ticket_res = self.client.get(f'/verify-ticket/{booking.reference_code}/')
        self.assertEqual(ticket_res.status_code, 200)
        self.assertContains(ticket_res, 'VALID RESERVED PASS')

    def test_cancellation_and_refund_flow(self):
        start = timezone.now() + timedelta(hours=4)
        end = start + timedelta(hours=6)

        booking = Booking.objects.create(
            user=self.user,
            guest_name="Test Driver",
            guest_email="driver@example.com",
            guest_phone="555-1234",
            facility=self.facility,
            floor=self.floor,
            slot=self.slot,
            vehicle_plate="TST-999",
            start_time=start,
            end_time=end,
            hourly_rate=Decimal("10.00"),
            base_price=Decimal("20.00"),
            service_fee=Decimal("1.50"),
            tax_amount=Decimal("1.72"),
            total_price=Decimal("23.22"),
            status="confirmed",
        )
        payment = Payment.objects.create(
            booking=booking,
            transaction_id="TXN_TEST_REFUND",
            amount=Decimal("23.22"),
            status="successful",
        )
        self.slot.status = "occupied"
        self.slot.save()

        # Login user
        self.client.login(username="testdriver", password="TestPassword123!")
        
        # Post cancellation
        cancel_res = self.client.post(f'/booking/{booking.reference_code}/cancel/', {'reason': 'Trip rescheduled'})
        self.assertEqual(cancel_res.status_code, 302)

        booking.refresh_from_db()
        payment.refresh_from_db()
        self.slot.refresh_from_db()

        self.assertEqual(booking.status, "cancelled")
        self.assertEqual(payment.status, "refunded")
        self.assertEqual(self.slot.status, "available")

    def test_staff_gate_check_in_and_out(self):
        start = timezone.now() - timedelta(minutes=10)
        end = start + timedelta(hours=2)

        booking = Booking.objects.create(
            user=self.user,
            guest_name="Gate Driver",
            guest_email="gatedriver@example.com",
            guest_phone="555-9876",
            facility=self.facility,
            floor=self.floor,
            slot=self.slot,
            vehicle_plate="GATE-101",
            start_time=start,
            end_time=end,
            hourly_rate=Decimal("10.00"),
            base_price=Decimal("20.00"),
            service_fee=Decimal("1.50"),
            tax_amount=Decimal("1.72"),
            total_price=Decimal("23.22"),
            status="confirmed",
        )

        self.client.login(username="adminuser", password="AdminPassword123!")

        # Gate Check-in
        check_in_res = self.client.post(f'/verify-ticket/{booking.reference_code}/', {'gate_action': 'check_in'})
        self.assertEqual(check_in_res.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'checked_in')
        self.assertIsNotNone(booking.checked_in_at)

        # Gate Complete (Checkout)
        check_out_res = self.client.post(f'/verify-ticket/{booking.reference_code}/', {'gate_action': 'complete'})
        self.assertEqual(check_out_res.status_code, 302)
        booking.refresh_from_db()
        self.slot.refresh_from_db()
        self.assertEqual(booking.status, 'completed')
        self.assertEqual(self.slot.status, 'available')

    def test_contact_form_submission(self):
        post_data = {
            'name': 'James Miller',
            'email': 'james@example.com',
            'phone': '555-8888',
            'subject': 'Monthly Corporate Fleet Parking',
            'message': 'We would like to reserve 10 dedicated bays for executive vehicles.'
        }
        res = self.client.post('/contact/', post_data)
        self.assertEqual(res.status_code, 302)
        self.assertTrue(ContactMessage.objects.filter(email='james@example.com').exists())

    def test_admin_portal_security_restrictions(self):
        # 1. Unauthenticated user must be redirected to dedicated admin login
        res_anon = self.client.get('/admin-portal/')
        self.assertEqual(res_anon.status_code, 302)
        self.assertTrue('/admin-portal/login/' in res_anon.url)

        # 2. Customer user MUST be blocked with HTTP 403 Forbidden!
        self.client.login(username="testdriver", password="TestPassword123!")
        res_cust = self.client.get('/admin-portal/')
        self.assertEqual(res_cust.status_code, 403)
        self.assertContains(res_cust, 'Restricted Administrator Area', status_code=403)

        # 3. Customer cannot login via admin login form
        self.client.logout()
        res_fake_admin = self.client.post('/admin-portal/login/', {
            'username': 'testdriver',
            'password': 'TestPassword123!'
        })
        self.assertEqual(res_fake_admin.status_code, 200)
        self.assertContains(res_fake_admin, 'ACCESS FORBIDDEN')

        # 4. Authorized admin can access console
        self.client.login(username="adminuser", password="AdminPassword123!")
        res_admin = self.client.get('/admin-portal/')
        self.assertEqual(res_admin.status_code, 200)
        self.assertContains(res_admin, 'Executive Operations Console')

    def test_admin_register_and_rewrite_facility_with_sql_sync(self):
        self.client.login(username="adminuser", password="AdminPassword123!")

        # 1. Register New Parking Facility with photos & details
        new_place_data = {
            'create_facility': '1',
            'name': 'Aerocity Worldmark SkyDeck Parking',
            'slug': 'aerocity-worldmark-skydeck',
            'tagline': 'Premium multi-tier business hub parking',
            'address': 'Asset Area 8, Hospitality District, Aerocity',
            'city': 'New Delhi (Delhi)',
            'postal_code': '110037',
            'latitude': 28.5510,
            'longitude': 77.1210,
            'hourly_rate': Decimal('80.00'),
            'daily_rate': Decimal('450.00'),
            'image_url': 'https://images.unsplash.com/photo-1590674899484-d5640e854abe',
            'gallery_urls': 'https://images.unsplash.com/photo-1506521781263-d8422e82f27a, https://images.unsplash.com/photo-1563720223185-11003d516935',
            'description': 'Executive covered parking facility at Aerocity with 24/7 security and ultra-fast EV chargers.',
            'amenities_text': 'Covered Parking, 24/7 CCTV, Valet, Fast EV Charging',
            'ev_charging_available': True,
            'ev_charger_types': 'CCS2 60kW DC Fast Charge',
            'is_24_7': True,
            'is_active': True,
            'is_featured': True,
            'floors_count': 3,
            'slots_per_floor': 6,
        }
        res_create = self.client.post('/admin-portal/', new_place_data)
        self.assertEqual(res_create.status_code, 302)

        created_facility = ParkingFacility.objects.get(slug='aerocity-worldmark-skydeck')
        self.assertEqual(created_facility.name, 'Aerocity Worldmark SkyDeck Parking')
        self.assertEqual(created_facility.slots.count(), 18) # 3 floors * 6 slots = 18 bays
        self.assertTrue(len(created_facility.gallery_images) >= 2)

        # 2. Rewrite / Edit Option for Old Place
        edit_data = {
            'name': 'Aerocity Worldmark SkyDeck Parking (Renovated & Expanded)',
            'slug': 'aerocity-worldmark-skydeck',
            'tagline': 'Upgraded 24/7 luxury parking with premium EV lounge',
            'address': 'Asset Area 8, Hospitality District, Aerocity',
            'city': 'New Delhi (Delhi)',
            'postal_code': '110037',
            'latitude': 28.5510,
            'longitude': 77.1210,
            'hourly_rate': Decimal('90.00'), # Price rewritten
            'daily_rate': Decimal('500.00'),
            'image_url': 'https://images.unsplash.com/photo-1506521781263-d8422e82f27a',
            'gallery_urls': 'https://images.unsplash.com/photo-1590674899484-d5640e854abe',
            'description': 'Newly renovated luxury multi-level parking deck with biometric barriers and VIP valet services.',
            'amenities_text': 'Covered Parking, 24/7 CCTV, VIP Valet, Fast EV Charging, Car Spa',
            'ev_charging_available': True,
            'ev_charger_types': 'CCS2 120kW Supercharger',
            'is_24_7': True,
            'is_active': True,
            'is_featured': True,
            'cancellation_hours_before': 2,
        }
        res_edit = self.client.post(f'/admin-portal/facility/{created_facility.id}/edit/', edit_data)
        self.assertEqual(res_edit.status_code, 302)

        created_facility.refresh_from_db()
        self.assertEqual(created_facility.name, 'Aerocity Worldmark SkyDeck Parking (Renovated & Expanded)')
        self.assertEqual(created_facility.hourly_rate, Decimal('90.00'))
        self.assertIn('Car Spa', created_facility.amenities)

        # 3. Verify SQL Export Download View
        res_sql = self.client.get('/admin-portal/sql-export/download/')
        self.assertEqual(res_sql.status_code, 200)
        self.assertEqual(res_sql['Content-Type'], 'application/sql')
        sql_content = res_sql.content.decode('utf-8')
        self.assertIn('Aerocity Worldmark SkyDeck Parking (Renovated & Expanded)', sql_content)
        self.assertIn('90.00', sql_content)

    def test_admin_qr_scanner_ajax_workflow(self):
        # 1. Driver creates a booking
        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=3)
        booking = Booking.objects.create(
            user=self.user,
            guest_name="Vikram Sethi",
            guest_email="vikram@example.in",
            guest_phone="+91 98100 12345",
            facility=self.facility,
            floor=self.floor,
            slot=self.slot,
            vehicle_plate="DL-03-AQ-9999",
            start_time=start,
            end_time=end,
            hourly_rate=Decimal("50.00"),
            base_price=Decimal("100.00"),
            service_fee=Decimal("15.00"),
            tax_amount=Decimal("0.00"),
            total_price=Decimal("115.00"),
            status="confirmed",
        )

        # 2. QR Scanner AJAX lookup with raw reference and full URL
        res_lookup = self.client.get(f'/verify-ticket/?reference={booking.reference_code}&ajax=1')
        self.assertEqual(res_lookup.status_code, 200)
        data = res_lookup.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['vehicle_plate'], 'DL-03-AQ-9999')
        self.assertEqual(data['status'], 'confirmed')

        # Full URL scan support (from driver's QR code)
        qr_url = f"https://my-domain.run.pinggy-free.link/verify-ticket/{booking.reference_code}/"
        res_url_lookup = self.client.get(f'/verify-ticket/?reference={qr_url}&ajax=1')
        self.assertEqual(res_url_lookup.status_code, 200)
        self.assertEqual(res_url_lookup.json()['reference'], booking.reference_code)

        # 3. Staff check-in action via scanner
        self.client.login(username="adminuser", password="AdminPassword123!")
        res_checkin = self.client.post(
            f'/verify-ticket/?reference={booking.reference_code}&ajax=1',
            {'gate_action': 'check_in'},
            headers={'X-Requested-With': 'XMLHttpRequest'}
        )
        self.assertEqual(res_checkin.status_code, 200)
        self.assertEqual(res_checkin.json()['new_status'], 'checked_in')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'checked_in')
        self.assertIsNotNone(booking.checked_in_at)

        # 4. Staff check-out action via scanner
        res_checkout = self.client.post(
            f'/verify-ticket/?reference={booking.reference_code}&ajax=1',
            {'gate_action': 'complete'},
            headers={'X-Requested-With': 'XMLHttpRequest'}
        )
        self.assertEqual(res_checkout.status_code, 200)
        self.assertEqual(res_checkout.json()['new_status'], 'completed')
        booking.refresh_from_db()
        self.slot.refresh_from_db()
        self.assertEqual(booking.status, 'completed')
        self.assertEqual(self.slot.status, 'available')

    def test_smart_automations_no_show_and_overstay(self):
        """Test background automations: no-show release, overstay calculation, and slot healing."""
        from parking_app.automations import run_system_automations, calculate_booking_overstay

        # 1. Create a no-show booking (started 45 mins ago, never checked in)
        past_start = timezone.now() - timedelta(minutes=45)
        past_end = past_start + timedelta(hours=2)
        no_show_booking = Booking.objects.create(
            guest_name="No Show Driver",
            guest_email="noshow@example.com",
            guest_phone="555-0000",
            facility=self.facility,
            floor=self.floor,
            slot=self.slot,
            vehicle_plate="DL-01-NS-1111",
            start_time=past_start,
            end_time=past_end,
            hourly_rate=Decimal("50.00"),
            base_price=Decimal("100.00"),
            service_fee=Decimal("1.50"),
            tax_amount=Decimal("18.00"),
            total_price=Decimal("119.50"),
            status='confirmed',
        )
        self.slot.status = 'occupied'
        self.slot.save()

        # Run automations
        result = run_system_automations(no_show_grace_minutes=20)
        self.assertTrue(result['success'])
        self.assertGreaterEqual(result['summary']['no_shows_released'], 1)

        no_show_booking.refresh_from_db()
        self.slot.refresh_from_db()
        self.assertEqual(no_show_booking.status, 'cancelled')
        self.assertIn('No-Show', no_show_booking.cancellation_reason)
        self.assertEqual(self.slot.status, 'available')

        # 2. Test overstay calculation
        checked_in_booking = Booking.objects.create(
            guest_name="Overstay Driver",
            guest_email="overstay@example.com",
            guest_phone="555-2222",
            facility=self.facility,
            floor=self.floor,
            slot=self.slot,
            vehicle_plate="UP-16-OV-2222",
            start_time=timezone.now() - timedelta(hours=3),
            end_time=timezone.now() - timedelta(minutes=50), # 50 mins past end time
            hourly_rate=Decimal("50.00"),
            base_price=Decimal("100.00"),
            service_fee=Decimal("1.50"),
            tax_amount=Decimal("18.00"),
            total_price=Decimal("119.50"),
            status='checked_in',
            checked_in_at=timezone.now() - timedelta(hours=3),
        )
        overstay = calculate_booking_overstay(checked_in_booking)
        self.assertTrue(overstay['has_overstay'])
        self.assertTrue(overstay['exceeded_grace'])
        self.assertEqual(overstay['overstay_hours'], 1)
        self.assertGreater(overstay['penalty_amount'], 0)

        # 3. Test Admin Automations UI
        self.client.login(username="adminuser", password="AdminPassword123!")
        res_ui = self.client.get('/admin-portal/automations/')
        self.assertEqual(res_ui.status_code, 200)
        self.assertContains(res_ui, "Smart Operations & Automations Console")

        # Test AJAX Run Endpoint
        res_run = self.client.get('/admin-portal/automations/run/?ajax=1', headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(res_run.status_code, 200)
        self.assertTrue(res_run.json()['success'])

    def test_ai_copilot_assistant_api(self):
        """Test ParkEase Conversational AI Copilot NLP API."""
        # Test Greeting
        res_greet = self.client.get('/api/ai-copilot/?message=hello')
        self.assertEqual(res_greet.status_code, 200)
        data_greet = res_greet.json()
        self.assertEqual(data_greet['intent'], 'greeting')
        self.assertTrue(len(data_greet['suggestions']) > 0)

        # Test EV Search
        res_ev = self.client.post(
            '/api/ai-copilot/',
            data=json.dumps({'message': 'Where can I find EV superchargers?'}),
            content_type='application/json'
        )
        self.assertEqual(res_ev.status_code, 200)
        data_ev = res_ev.json()
        self.assertEqual(data_ev['intent'], 'ev_search')

        # Test Pricing
        res_price = self.client.post(
            '/api/ai-copilot/',
            data=json.dumps({'message': 'What are your parking tariffs and rates?'}),
            content_type='application/json'
        )
        self.assertEqual(res_price.status_code, 200)
        self.assertEqual(res_price.json()['intent'], 'pricing_info')

        # Test Emergency Protocol
        res_emerg = self.client.post(
            '/api/ai-copilot/',
            data=json.dumps({'message': 'Can an ambulance get emergency priority?'}),
            content_type='application/json'
        )
        self.assertEqual(res_emerg.status_code, 200)
        self.assertEqual(res_emerg.json()['intent'], 'emergency_protocol')

    def test_binary_min_heap_priority_queue(self):
        """Test Binary Min-Heap Priority Queue (DSA) O(log n) dispatch and O(1) peek."""
        heap = BinaryMinHeapPriorityQueue()
        self.assertTrue(heap.is_empty())

        # Push items out of order: P4, P2, P1, P3
        req_p4 = EmergencyRequest(
            priority_tier='P4',
            vehicle_plate='DL-01-P4',
            emergency_type='walkin',
            facility_name='AIIMS Hospital',
            driver_name='General Driver'
        )
        req_p2 = EmergencyRequest(
            priority_tier='P2',
            vehicle_plate='DL-02-P2',
            emergency_type='emergency_car',
            facility_name='AIIMS Hospital',
            driver_name='Dr. Mehta'
        )
        req_p1 = EmergencyRequest(
            priority_tier='P1',
            vehicle_plate='DL-03-P1',
            emergency_type='ambulance',
            facility_name='AIIMS Hospital',
            driver_name='Ambulance Unit 1'
        )
        req_p3 = EmergencyRequest(
            priority_tier='P3',
            vehicle_plate='DL-04-P3',
            emergency_type='prebooked',
            facility_name='AIIMS Hospital',
            driver_name='Standard Driver'
        )

        heap.push(req_p4)
        heap.push(req_p2)
        heap.push(req_p1)
        heap.push(req_p3)

        self.assertEqual(len(heap), 4)

        # O(1) Peak Inspection should return P1 (Ambulance) without removing it
        peek_top = heap.peek()
        self.assertIsNotNone(peek_top)
        self.assertEqual(peek_top.priority_tier, 'P1')
        self.assertEqual(peek_top.urgency_key, 1)
        self.assertEqual(len(heap), 4)

        # O(log n) Popping should dispatch in strict priority order: P1 -> P2 -> P3 -> P4
        popped_1 = heap.pop()
        self.assertEqual(popped_1.priority_tier, 'P1')
        self.assertEqual(popped_1.vehicle_plate, 'DL-03-P1')

        popped_2 = heap.pop()
        self.assertEqual(popped_2.priority_tier, 'P2')
        self.assertEqual(popped_2.vehicle_plate, 'DL-02-P2')

        popped_3 = heap.pop()
        self.assertEqual(popped_3.priority_tier, 'P3')
        self.assertEqual(popped_3.vehicle_plate, 'DL-04-P3')

        popped_4 = heap.pop()
        self.assertEqual(popped_4.priority_tier, 'P4')
        self.assertEqual(popped_4.vehicle_plate, 'DL-01-P4')

        self.assertTrue(heap.is_empty())

    def test_emergency_pricing_discount_and_surge(self):
        """Test Hospital 50% discount vs Airport 50% surge tariff."""
        start = timezone.now()
        end = start + timedelta(hours=2)

        # 1. Hospital facility: base rate 50/hr * 2h = 100
        hospital_facility = ParkingFacility.objects.create(
            name="AIIMS Emergency Trauma Deck",
            slug="aiims-test",
            address="Ring Road",
            city="New Delhi",
            hourly_rate=Decimal("50.00"),
            facility_type="hospital",
            is_active=True,
        )
        hosp_quote = calculate_parking_quote(
            hospital_facility, self.slot, start, end, is_emergency=True, priority_tier='P1'
        )
        # Base: 100, 50% discount = -50 -> discounted base = 50. Total with fee and tax is lower!
        self.assertEqual(hosp_quote['emergency_discount'], Decimal('50.00'))
        self.assertEqual(hosp_quote['emergency_surge'], Decimal('0.00'))
        self.assertLess(hosp_quote['total_price'], Decimal('100.00'))

        # 2. Airport facility: base rate 50/hr * 2h = 100
        airport_facility = ParkingFacility.objects.create(
            name="IGI Terminal 3 SkyPark MLCP",
            slug="igi-t3-test",
            address="Terminal 3",
            city="New Delhi",
            hourly_rate=Decimal("50.00"),
            facility_type="airport",
            is_active=True,
        )
        air_quote = calculate_parking_quote(
            airport_facility, self.slot, start, end, is_emergency=True, priority_tier='P2'
        )
        # Base: 100, 50% surge = +50 -> surcharged base = 150.
        self.assertEqual(air_quote['emergency_surge'], Decimal('50.00'))
        self.assertEqual(air_quote['emergency_discount'], Decimal('0.00'))
        self.assertGreater(air_quote['total_price'], Decimal('150.00'))

    def test_emergency_slot_blocking_for_general_driver(self):
        """Verify non-emergency drivers cannot take an emergency-reserved slot."""
        emergency_slot = ParkingSlot.objects.create(
            facility=self.facility,
            floor=self.floor,
            slot_number="EMERG-01",
            vehicle_type="sedan",
            status="available",
            is_emergency_reserved=True,
        )
        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)

        post_data = {
            'confirm_and_pay': '1',
            'slot_id': emergency_slot.id,
            'start_time': start.isoformat(),
            'end_time': end.isoformat(),
            'guest_name': 'Regular Driver',
            'guest_email': 'reg@example.in',
            'guest_phone': '+91 99999 11111',
            'vehicle_plate': 'DL-10-AA-1111',
            'is_emergency': '0', # Non-emergency driver
        }

        response = self.client.post('/book/', post_data)
        # Should redirect back to facility page with error message
        self.assertEqual(response.status_code, 302)
        # Slot must still be available
        emergency_slot.refresh_from_db()
        self.assertEqual(emergency_slot.status, 'available')

    def test_airport_mandatory_ticket_upload(self):
        """Verify airport urgent priority bay requires ticket upload."""
        airport_facility = ParkingFacility.objects.create(
            name="IGI SkyPark MLCP",
            slug="igi-skypark-test",
            address="IGI Airport",
            city="New Delhi",
            hourly_rate=Decimal("100.00"),
            facility_type="airport",
            is_active=True,
        )
        floor = ParkingFloor.objects.create(facility=airport_facility, floor_name="P1", floor_number=1)
        slot = ParkingSlot.objects.create(facility=airport_facility, floor=floor, slot_number="AIR-01", is_emergency_reserved=True)

        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=3)

        # 1. Attempt checkout without flight ticket file -> fails validation
        post_data_no_file = {
            'confirm_and_pay': '1',
            'slot_id': slot.id,
            'start_time': start.isoformat(),
            'end_time': end.isoformat(),
            'guest_name': 'Transit Flyer',
            'guest_email': 'flyer@example.in',
            'guest_phone': '+91 88888 22222',
            'vehicle_plate': 'DL-05-FL-5555',
            'is_emergency': '1',
            'priority_tier': 'P2',
        }
        res_no_file = self.client.post('/book/', post_data_no_file)
        self.assertEqual(res_no_file.status_code, 200) # Re-renders checkout with error
        self.assertContains(res_no_file, "Airport Urgent Transit Bay requires flight ticket")

        # 2. Attempt checkout WITH dummy flight ticket file -> succeeds!
        fake_ticket = SimpleUploadedFile("flight_ticket.pdf", b"%PDF-1.4 dummy flight ticket content", content_type="application/pdf")
        post_data_with_file = dict(post_data_no_file)
        post_data_with_file['verification_document'] = fake_ticket

        res_with_file = self.client.post('/book/', post_data_with_file)
        self.assertEqual(res_with_file.status_code, 302)
        booking = Booking.objects.get(vehicle_plate='DL-05-FL-5555')
        self.assertEqual(booking.verification_status, 'verified')
        self.assertTrue(bool(booking.verification_document))

    def test_hospital_grace_window_and_hourly_penalty(self):
        """Verify Hospital 6-Hour Grace Window and ₹200/hr Overdue Penalty."""
        hosp_facility = ParkingFacility.objects.create(
            name="Apollo Emergency Hub",
            slug="apollo-test",
            address="Sarita Vihar",
            city="New Delhi",
            hourly_rate=Decimal("40.00"),
            facility_type="hospital",
            is_active=True,
        )
        floor = ParkingFloor.objects.create(facility=hosp_facility, floor_name="G", floor_number=1)
        slot = ParkingSlot.objects.create(facility=hosp_facility, floor=floor, slot_number="HOSP-01", is_emergency_reserved=True)

        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=4)

        # 1. Fast-track booking without immediate file upload
        post_data = {
            'confirm_and_pay': '1',
            'slot_id': slot.id,
            'start_time': start.isoformat(),
            'end_time': end.isoformat(),
            'guest_name': 'Emergency Patient Family',
            'guest_email': 'patient@example.in',
            'guest_phone': '+91 77777 33333',
            'vehicle_plate': 'DL-09-EM-9999',
            'is_emergency': '1',
            'priority_tier': 'P1',
            'emergency_type': 'emergency_car',
        }
        res = self.client.post('/book/', post_data)
        self.assertEqual(res.status_code, 302)

        booking = Booking.objects.get(vehicle_plate='DL-09-EM-9999')
        self.assertEqual(booking.verification_status, 'pending')
        self.assertIsNotNone(booking.document_deadline)

        # 2. Check penalty within 6-hour window -> penalty is 0
        now = timezone.now()
        penalty_check_1 = calculate_hospital_document_penalty(booking, current_time=now)
        self.assertFalse(penalty_check_1['has_penalty'])
        self.assertEqual(penalty_check_1['total_penalty'], 0.0)

        # 3. Check penalty 8 hours later (2 hours overdue) -> penalty is ₹400 (2 hrs * 200)
        time_8h_later = booking.document_deadline + timedelta(hours=2)
        penalty_check_2 = calculate_hospital_document_penalty(booking, current_time=time_8h_later)
        self.assertTrue(penalty_check_2['has_penalty'])
        self.assertEqual(penalty_check_2['overdue_hours'], 2)
        self.assertEqual(penalty_check_2['total_penalty'], 400.0)

        # 4. Upload hospital paperwork via booking_upload_document_view
        fake_doc = SimpleUploadedFile("admission_slip.pdf", b"%PDF-1.4 dummy admission slip", content_type="application/pdf")
        upload_res = self.client.post(
            f"/booking/{booking.reference_code}/upload-document/",
            {'verification_document': fake_doc}
        )
        self.assertEqual(upload_res.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.verification_status, 'submitted')
        self.assertTrue(bool(booking.verification_document))

        # 5. Admin approves and verifies document
        self.client.login(username="adminuser", password="AdminPassword123!")
        verify_res = self.client.get(f"/admin-portal/booking/{booking.reference_code}/verify-doc/")
        self.assertEqual(verify_res.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.verification_status, 'verified')
        self.assertEqual(booking.emergency_penalty, Decimal('0.00'))

    def test_user_penalty_view_and_payment_option(self):
        """
        Verify that a user can see their overdue/penalty fees,
        and submit payment using the dedicated penalty payment option.
        """
        hosp_facility = ParkingFacility.objects.create(
            name="Max Super Speciality Hospital",
            slug="max-hospital-test",
            address="Saket",
            city="New Delhi",
            hourly_rate=Decimal("60.00"),
            facility_type="hospital",
            is_active=True,
        )
        floor = ParkingFloor.objects.create(facility=hosp_facility, floor_name="P1", floor_number=1)
        slot = ParkingSlot.objects.create(facility=hosp_facility, floor=floor, slot_number="MAX-EM-01", is_emergency_reserved=True)

        # Create emergency booking with 6-hr grace deadline set 1h50m in the past (2 billable overdue hours @ 200/hr = 400)
        past_deadline = timezone.now() - timedelta(hours=1, minutes=50)
        booking = Booking.objects.create(
            user=self.user,
            guest_name="Rohan Sharma",
            guest_email="rohan@example.in",
            guest_phone="+91 98111 22334",
            facility=hosp_facility,
            floor=floor,
            slot=slot,
            vehicle_plate="DL-03-EM-8888",
            start_time=timezone.now() - timedelta(hours=2),
            end_time=timezone.now() + timedelta(hours=2),
            duration_hours=4.0,
            hourly_rate=Decimal("30.00"),
            base_price=Decimal("120.00"),
            service_fee=Decimal("1.50"),
            tax_amount=Decimal("9.72"),
            total_price=Decimal("131.22"),
            status='confirmed',
            is_emergency=True,
            priority_tier='P1',
            verification_status='pending',
            document_deadline=past_deadline,
            emergency_penalty=Decimal('400.00'), # 2 hours overdue * ₹200/hr
        )

        # 1. Verify penalty detection on booking model properties
        self.assertTrue(booking.has_penalty)
        self.assertEqual(booking.total_outstanding_penalty, Decimal('400.00'))

        # 2. Test GET on penalty payment view: user inspects penalty breakdown
        self.client.login(username="testdriver", password="TestPassword123!")
        pay_url = f"/booking/{booking.reference_code}/pay-penalty/"
        res_get = self.client.get(pay_url)
        self.assertEqual(res_get.status_code, 200)
        self.assertContains(res_get, "Settle Outstanding Penalty & Overdue Pays")
        self.assertContains(res_get, "Total Penalty Due")
        self.assertContains(res_get, "400.00")
        self.assertContains(res_get, "Hospital 6-Hour Document Grace Non-Compliance")

        # 3. Test booking confirmation and dashboard show the penalty payment option
        res_conf = self.client.get(f"/booking/{booking.reference_code}/")
        self.assertEqual(res_conf.status_code, 200)
        self.assertContains(res_conf, "Outstanding Overdue Penalty Payable")
        self.assertContains(res_conf, "Pay Penalty Online")

        res_dash = self.client.get("/dashboard/")
        self.assertEqual(res_dash.status_code, 200)
        self.assertContains(res_dash, "Outstanding Overdue Penalties")
        self.assertContains(res_dash, "Pay Penalty")

        # 4. Test POST submission to pay penalty
        post_data = {
            'payment_method': 'UPI Instant (GPay / PhonePe / Paytm)',
        }
        res_post = self.client.post(pay_url, post_data)
        self.assertEqual(res_post.status_code, 302)
        self.assertRedirects(res_post, f"/booking/{booking.reference_code}/")

        # 5. Verify database updates and PenaltyPayment record creation
        booking.refresh_from_db()
        self.assertTrue(booking.penalty_settled)
        self.assertEqual(booking.penalty_paid, Decimal('400.00'))
        self.assertEqual(booking.emergency_penalty, Decimal('0.00'))
        self.assertFalse(booking.has_penalty)
        self.assertEqual(booking.total_outstanding_penalty, Decimal('0.00'))

        # PenaltyPayment ledger check
        penalty_payment = PenaltyPayment.objects.get(booking=booking)
        self.assertEqual(penalty_payment.amount, Decimal('400.00'))
        self.assertEqual(penalty_payment.status, 'successful')
        self.assertIn("PEN_", penalty_payment.transaction_id)
        self.assertEqual(penalty_payment.payment_method, 'UPI Instant (GPay / PhonePe / Paytm)')

        # 6. Verify confirmation page displays the settled clearance badge
        res_conf_settled = self.client.get(f"/booking/{booking.reference_code}/")
        self.assertEqual(res_conf_settled.status_code, 200)
        self.assertContains(res_conf_settled, "Overdue Penalty Settled")
        self.assertContains(res_conf_settled, "CLEARED")

