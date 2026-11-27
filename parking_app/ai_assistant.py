"""
ParkEase AI Copilot: Conversational NLP Assistant Engine
Provides contextual, natural language assistance:
- Real-time facility & bay discovery with multi-criteria filtering (location, EV chargers, price).
- Instant booking retrieval via reference codes or license plates.
- Policy, tariff, emergency priority, and gate scanner guidance.
- Deterministic semantic parsing with optional LLM augmentation.
"""

import re
from django.utils import timezone
from .models import ParkingFacility, ParkingSlot, Booking


class ParkEaseAICopilot:
    """
    Intelligent Conversational Agent for ParkEase Mobility.
    """

    GREETING_PATTERNS = [
        r'\b(hi|hello|hey|greetings|good morning|good afternoon|good evening)\b',
        r'\bwho are you\b',
        r'\bwhat can you do\b',
    ]

    PRICING_PATTERNS = [
        r'\b(price|pricing|rate|rates|tariff|tariffs|cost|how much|fee|fees|gst|charge|charges)\b',
    ]

    CANCELLATION_PATTERNS = [
        r'\b(cancel|cancellation|refund|money back|can i cancel)\b',
    ]

    EMERGENCY_PATTERNS = [
        r'\b(emergency|ambulance|priority|hospital|urgent|priority 1|p1)\b',
    ]

    QR_GATE_PATTERNS = [
        r'\b(qr|scanner|gate|barrier|how to enter|how to exit|check in|check out|optical)\b',
    ]

    EV_PATTERNS = [
        r'\b(ev|electric|charger|charging|supercharger|ccs2|type-2|type 2)\b',
    ]

    TRACK_PATTERNS = [
        r'\b(track|status|my booking|my ticket|where is my car|find my pass|lookup|check ticket)\b',
    ]

    REF_CODE_REGEX = r'\b(PK-[A-Z0-9]{4,10})\b'
    PLATE_REGEX = r'\b([A-Z]{2}[ -]?[0-9]{1,2}[ -]?[A-Z]{1,3}[ -]?[0-9]{4})\b'

    def process_message(self, user_message, user=None):
        """
        Main entry point for processing a user's conversational message.
        Returns a dict:
        {
            'reply': str,
            'suggestions': list of str,
            'cards': list of dict,
            'intent': str
        }
        """
        raw_msg = (user_message or '').strip()
        msg = raw_msg.lower()

        if not msg:
            return self._default_welcome()

        # 1. Check for Reference Code or Vehicle Plate direct lookup
        ref_match = re.search(self.REF_CODE_REGEX, raw_msg, re.IGNORECASE)
        plate_match = re.search(self.PLATE_REGEX, raw_msg, re.IGNORECASE)

        if ref_match:
            return self._handle_reference_lookup(ref_match.group(1).upper())
        if plate_match and any(re.search(p, msg) for p in self.TRACK_PATTERNS + [r'\b(plate|car|vehicle|number)\b']):
            return self._handle_plate_lookup(plate_match.group(1).upper().replace(" ", "-"))

        # 2. Check for Specific Intents
        if any(re.search(p, msg) for p in self.TRACK_PATTERNS):
            return self._handle_general_tracking(user)

        if any(re.search(p, msg) for p in self.EV_PATTERNS):
            return self._handle_ev_search(msg)

        if any(re.search(p, msg) for p in self.EMERGENCY_PATTERNS):
            return self._handle_emergency_inquiry()

        if any(re.search(p, msg) for p in self.CANCELLATION_PATTERNS):
            return self._handle_cancellation_policy()

        if any(re.search(p, msg) for p in self.PRICING_PATTERNS):
            return self._handle_pricing_inquiry()

        if any(re.search(p, msg) for p in self.QR_GATE_PATTERNS):
            return self._handle_gate_instructions()

        if any(re.search(p, msg) for p in self.GREETING_PATTERNS):
            return self._handle_greeting()

        # 3. Location / Facility Search by Name or City
        location_result = self._handle_location_search(msg)
        if location_result:
            return location_result

        # 4. Fallback / General Helpful Guidance
        return self._handle_fallback(raw_msg)

    def _default_welcome(self):
        return {
            'intent': 'welcome',
            'reply': (
                "👋 Hello! I'm **ParkEase AI Copilot**, your intelligent parking assistant.\n\n"
                "I can help you with:\n"
                "• Finding guaranteed parking spots and EV fast-chargers across Delhi NCR & Noida\n"
                "• Tracking your digital pass or checking vehicle status\n"
                "• Explaining tariffs, cancellation policies, and emergency priority access\n\n"
                "What can I help you find today?"
            ),
            'suggestions': ["⚡ Find EV Parking", "🔍 Track My Booking", "💰 View Tariff Rates", "📍 Bennett University Spots"],
            'cards': []
        }

    def _handle_greeting(self):
        return {
            'intent': 'greeting',
            'reply': (
                "👋 Hello! How can I assist your journey today?\n\n"
                "You can ask me to find parking near a landmark, track an active ticket, or locate electric vehicle fast-chargers!"
            ),
            'suggestions': ["⚡ Find EV Parking", "🏢 Facilities in Noida", "🔍 Track Booking", "❓ Tariff & Rules"],
            'cards': []
        }

    def _handle_reference_lookup(self, ref_code):
        try:
            booking = Booking.objects.select_related('facility', 'slot', 'floor').get(reference_code=ref_code)
            status_map = {
                'confirmed': '🟢 Confirmed & Paid (Ready for Entry)',
                'checked_in': '🚙 Checked In & Parked',
                'completed': '🏁 Completed (Slot Released)',
                'cancelled': '❌ Cancelled & Refunded',
            }
            status_text = status_map.get(booking.status, booking.get_status_display())
            
            reply = (
                f"🎫 **Found Booking Pass: `{booking.reference_code}`**\n\n"
                f"• **Status:** {status_text}\n"
                f"• **Facility:** {booking.facility.name}\n"
                f"• **Assigned Bay:** **{booking.slot.slot_number}** ({booking.floor.floor_name if booking.floor else 'Main Deck'})\n"
                f"• **Vehicle Plate:** `{booking.vehicle_plate}` ({booking.get_vehicle_type_display})\n"
                f"• **Valid Window:** {booking.start_time.strftime('%b %d, %I:%M %p')} to {booking.end_time.strftime('%I:%M %p')}\n"
                f"• **Total Paid:** ₹{booking.total_price:.2f}"
            )
            return {
                'intent': 'track_booking_success',
                'reply': reply,
                'suggestions': ["Show Pass QR Code", "Navigate to Bay", "Cancellation Rules"],
                'cards': [{
                    'title': booking.facility.name,
                    'subtitle': f"Bay {booking.slot.slot_number} • Plate {booking.vehicle_plate}",
                    'link': f"/booking/{booking.reference_code}/",
                    'link_text': "View Digital Pass & QR",
                    'badge': booking.status.upper()
                }]
            }
        except Booking.DoesNotExist:
            return {
                'intent': 'track_booking_not_found',
                'reply': (
                    f"⚠️ I couldn't find any booking with reference code **`{ref_code}`**.\n\n"
                    "Please double-check the code from your confirmation email or SMS, or provide your registered vehicle license plate number."
                ),
                'suggestions': ["🔍 Search by Plate Number", "🏢 Browse Facilities", "❓ Customer Helpline"],
                'cards': []
            }

    def _handle_plate_lookup(self, plate_number):
        bookings = Booking.objects.filter(
            vehicle_plate__icontains=plate_number.replace("-", "").replace(" ", "")
        ).select_related('facility', 'slot').order_by('-created_at')[:3]

        if not bookings:
            # Also try matching standard spaced or dashed plate
            clean_plate = plate_number.replace("-", " ")
            bookings = Booking.objects.filter(vehicle_plate__icontains=clean_plate).select_related('facility', 'slot').order_by('-created_at')[:3]

        if bookings:
            latest = bookings[0]
            reply = (
                f"🚗 **Vehicle Record Found for `{plate_number}`**\n\n"
                f"• **Recent Booking:** `{latest.reference_code}`\n"
                f"• **Facility:** {latest.facility.name}\n"
                f"• **Bay:** {latest.slot.slot_number}\n"
                f"• **Status:** {latest.get_status_display()}\n"
                f"• **Valid Until:** {latest.end_time.strftime('%b %d, %I:%M %p')}"
            )
            return {
                'intent': 'track_plate_success',
                'reply': reply,
                'suggestions': ["View Digital Pass", "Find Another Slot", "Pricing Info"],
                'cards': [{
                    'title': latest.facility.name,
                    'subtitle': f"Pass {latest.reference_code} • Slot {latest.slot.slot_number}",
                    'link': f"/booking/{latest.reference_code}/",
                    'link_text': "Open Digital Pass",
                    'badge': latest.status.upper()
                }]
            }

        return {
            'intent': 'track_plate_not_found',
            'reply': f"I couldn't find an active reservation for vehicle plate **`{plate_number}`**. Would you like to reserve a space now?",
            'suggestions': ["Book a Parking Space", "Browse Noida Garages", "Customer Support"],
            'cards': []
        }

    def _handle_general_tracking(self, user=None):
        if user and user.is_authenticated:
            recent = Booking.objects.filter(user=user).select_related('facility', 'slot').order_by('-created_at')[:3]
            if recent:
                cards = []
                for b in recent:
                    cards.append({
                        'title': b.facility.name,
                        'subtitle': f"Bay {b.slot.slot_number} • Plate {b.vehicle_plate}",
                        'link': f"/booking/{b.reference_code}/",
                        'link_text': "View Pass",
                        'badge': b.status.title()
                    })
                return {
                    'intent': 'user_bookings',
                    'reply': f"Here are your most recent booking passes, **{user.first_name or user.username}**:",
                    'suggestions': ["Find New Parking", "View Profile", "Tariff Rates"],
                    'cards': cards
                }

        return {
            'intent': 'ask_track_info',
            'reply': (
                "🔍 **To track your booking pass:**\n\n"
                "Please type your **Reference Code** (e.g. `PK-XXXXXX`) or your **Vehicle Plate Number** (e.g. `DL-03-AQ-9999`), and I will instantly look up your live pass status!"
            ),
            'suggestions': ["PK-7821A", "DL-03-AQ-9999", "View Facilities"],
            'cards': []
        }

    def _handle_ev_search(self, msg):
        facilities = ParkingFacility.objects.filter(
            is_active=True,
            ev_charging_available=True
        ).order_by('hourly_rate')[:4]

        cards = []
        for fac in facilities:
            cards.append({
                'title': fac.name,
                'subtitle': f"⚡ {fac.ev_charger_types or 'Fast EV Chargers'} • ₹{fac.hourly_rate:.0f}/hr",
                'link': f"/parking/{fac.slug}/",
                'link_text': "Select EV Bay",
                'badge': f"{fac.available_slots_count} Free"
            })

        reply = (
            "⚡ **Electric Vehicle (EV) Supercharger Facilities:**\n\n"
            "We have dedicated EV charging bays equipped with **60kW CCS2 DC Fast Chargers** and **22kW Type-2 AC Chargers** across Delhi NCR and Noida.\n"
            "Choose a location below to reserve your bay with a guaranteed charger:"
        )
        return {
            'intent': 'ev_search',
            'reply': reply,
            'suggestions': ["Bennett University EV", "Noida Sector 62 EV", "View All Locations"],
            'cards': cards
        }

    def _handle_location_search(self, msg):
        # Look for matching city or facility names
        keywords = ['noida', 'greater noida', 'delhi', 'gurugram', 'bennett', 'sector', 'cyber', 'connaught', 'mall', 'advant']
        found_kw = next((kw for kw in keywords if kw in msg), None)

        facilities = ParkingFacility.objects.filter(is_active=True)
        if found_kw:
            facilities = facilities.filter(
                name__icontains=found_kw
            ) | facilities.filter(
                city__icontains=found_kw
            ) | facilities.filter(
                address__icontains=found_kw
            )

        facilities = facilities.order_by('hourly_rate')[:4]
        if not facilities and not found_kw:
            return None

        cards = []
        for fac in facilities:
            cards.append({
                'title': fac.name,
                'subtitle': f"📍 {fac.city} • ₹{fac.hourly_rate:.0f}/hr • {fac.available_slots_count} bays free",
                'link': f"/parking/{fac.slug}/",
                'link_text': "Book Bay",
                'badge': "Available"
            })

        location_str = found_kw.title() if found_kw else "Delhi NCR"
        return {
            'intent': 'location_search',
            'reply': f"📍 **Available Parking Facilities near {location_str}:**\n\nSelect any facility below to view the interactive floor map and lock in your bay:",
            'suggestions': ["⚡ Show EV Chargers", "💰 Compare Tariffs", "🔍 Track Existing Pass"],
            'cards': cards
        }

    def _handle_pricing_inquiry(self):
        facilities = ParkingFacility.objects.filter(is_active=True).order_by('hourly_rate')[:3]
        fac_lines = []
        for f in facilities:
            fac_lines.append(f"• **{f.name}**: ₹{f.hourly_rate:.0f}/hour (Daily Cap: ₹{f.daily_rate:.0f})")

        reply = (
            "💰 **ParkEase Transparent Tariff Structure:**\n\n"
            + "\n".join(fac_lines) + "\n\n"
            "**Key Policies:**\n"
            "• **GST (Tax):** 18% standard integrated tax breakdown.\n"
            "• **Platform Fee:** Nominal ₹1.50 per booking session.\n"
            "• **Daily Maximum Cap:** Rates are automatically capped so you never overpay for extended stays.\n"
            "• **Overstay Rate:** If you stay past your booked window, a 1.5× rate applies only after a 10-minute grace period."
        )
        return {
            'intent': 'pricing_info',
            'reply': reply,
            'suggestions': ["Browse Facilities", "Cancellation Policy", "Book a Bay"],
            'cards': []
        }

    def _handle_cancellation_policy(self):
        reply = (
            "🔄 **ParkEase Free Cancellation & Refund Policy:**\n\n"
            "• **100% Full Refund:** You can cancel for free any time **before your scheduled entry window begins**.\n"
            "• **Instant Slot Release:** When you cancel, the bay is automatically freed for waiting drivers.\n"
            "• **Refund Processing:** Digital refunds are credited back to your original payment method in 1–3 business days.\n"
            "• **How to cancel:** Open your digital pass page and click the red **'Cancel Reservation'** button."
        )
        return {
            'intent': 'cancellation_policy',
            'reply': reply,
            'suggestions': ["🔍 Track My Booking", "View Facilities", "Help Helpline"],
            'cards': []
        }

    def _handle_emergency_inquiry(self):
        reply = (
            "🚑 **Emergency Priority Booking Protocol (DSA Min-Heap):**\n\n"
            "ParkEase features an automated **Emergency Preemption Queue** for ambulances and critical healthcare vehicles:\n\n"
            "1. **Priority 1 (P1) Classification:** Medical transport and ambulances are assigned highest urgency ($P_1$).\n"
            "2. **Instant Preemption:** If all stalls are full, a lower-priority walk-in vehicle is automatically moved to an overflow bay, and the barrier-adjacent slot is reserved for the ambulance.\n"
            "3. **Zero Queueing:** Emergency vehicles bypass general queues with direct optical barrier clearance.\n"
            "4. **Fee Waiver:** Displaced walk-in drivers receive automatic tariff waivers as courtesy."
        )
        return {
            'intent': 'emergency_protocol',
            'reply': reply,
            'suggestions': ["View Hospital Stalls", "Call Security Helpline", "Book Standard Slot"],
            'cards': []
        }

    def _handle_gate_instructions(self):
        reply = (
            "📱 **How Gate Barrier QR Verification Works:**\n\n"
            "1. **Generate Pass:** Complete booking to receive your encrypted digital QR pass on your phone.\n"
            "2. **Approach Barrier:** Drive to the entrance barrier lane.\n"
            "3. **Optical Scan:** Hold your phone in front of the gate scanner camera. The scanner recognizes the pass in **< 250 milliseconds**.\n"
            "4. **Barrier Lifts:** The barrier opens automatically with an audio chime and timestamps your entry.\n"
            "5. **Seamless Exit:** Repeat at the exit barrier upon checkout — your stall is automatically released!"
        )
        return {
            'intent': 'gate_instructions',
            'reply': reply,
            'suggestions': ["Launch Scanner Console", "Find Parking", "Track Booking"],
            'cards': []
        }

    def _handle_fallback(self, query):
        facilities = ParkingFacility.objects.filter(is_active=True).order_by('?')[:3]
        cards = []
        for f in facilities:
            cards.append({
                'title': f.name,
                'subtitle': f"📍 {f.city} • ₹{f.hourly_rate:.0f}/hr",
                'link': f"/parking/{f.slug}/",
                'link_text': "View Bays",
                'badge': "Active"
            })

        reply = (
            f"🤖 I noted your inquiry about *\"{query}\"*.\n\n"
            "Here are some helpful things I can do for you right away:\n"
            "• Search parking facilities by city or landmark (e.g. *\"Noida\"*, *\"Bennett University\"*)\n"
            "• Locate EV Supercharging bays (e.g. *\"EV chargers\"*)\n"
            "• Track an existing reservation by code or license plate\n"
            "• Explain pricing, cancellation, or emergency priority rules\n\n"
            "Or browse these popular locations:"
        )
        return {
            'intent': 'fallback',
            'reply': reply,
            'suggestions': ["⚡ Find EV Parking", "🔍 Track Pass", "💰 Tariffs", "📍 Greater Noida"],
            'cards': cards
        }
