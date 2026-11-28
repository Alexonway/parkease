from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid
import random
import string

def generate_booking_reference():
    digits = ''.join(random.choices(string.digits, k=6))
    return f"PK-{digits}"

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('staff', 'Parking Staff / Operator'),
        ('admin', 'Administrator'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    vehicle_plate = models.CharField(max_length=20, blank=True)
    vehicle_model = models.CharField(max_length=50, blank=True)
    vehicle_type = models.CharField(max_length=20, default='sedan')
    loyalty_points = models.IntegerField(default=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def loyalty_tier(self):
        if self.loyalty_points >= 500:
            return "Gold Member"
        elif self.loyalty_points >= 200:
            return "Silver Member"
        return "Classic Member"


class ParkingFacility(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=150, unique=True)
    tagline = models.CharField(max_length=200, blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20, blank=True)
    latitude = models.FloatField(default=40.7128)
    longitude = models.FloatField(default=-74.0060)
    
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, default=5.00)
    daily_rate = models.DecimalField(max_digits=6, decimal_places=2, default=35.00)
    currency = models.CharField(max_length=5, default='$')
    
    image_url = models.URLField(max_length=500, blank=True)
    gallery_images = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    
    FACILITY_TYPES = [
        ('general', 'General Commercial MLCP'),
        ('hospital', 'Hospital & Emergency Care Hub'),
        ('airport', 'Airport & Flight Transit Terminal'),
    ]
    facility_type = models.CharField(max_length=25, choices=FACILITY_TYPES, default='general')

    is_24_7 = models.BooleanField(default=True)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    rating = models.FloatField(default=4.8)
    review_count = models.IntegerField(default=24)
    
    amenities = models.JSONField(default=list, blank=True)
    ev_charging_available = models.BooleanField(default=True)
    ev_charger_types = models.CharField(max_length=100, default="Type 2 & CCS2 Fast Charge")
    cancellation_hours_before = models.IntegerField(default=2)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Parking Facilities"
        ordering = ['-is_featured', 'name']

    def __str__(self):
        return f"{self.name} - {self.city}"

    @property
    def total_slots_count(self):
        return self.slots.count()

    @property
    def available_slots_count(self):
        return self.slots.filter(status='available').count()

    @property
    def occupancy_percentage(self):
        total = self.total_slots_count
        if total == 0:
            return 0
        occupied = total - self.available_slots_count
        return int((occupied / total) * 100)

    @property
    def is_hospital(self):
        if self.facility_type == 'hospital':
            return True
        name_lower = self.name.lower()
        return any(k in name_lower for k in ['hospital', 'aiims', 'medanta', 'clinic', 'medical', 'emergency'])

    @property
    def is_airport(self):
        if self.facility_type == 'airport':
            return True
        name_lower = self.name.lower()
        return any(k in name_lower for k in ['airport', 'terminal', 'skypark', 'aerocity'])

    @property
    def is_emergency_priority_hub(self):
        return self.is_hospital or self.is_airport

    @property
    def emergency_slots(self):
        return self.slots.filter(is_emergency_reserved=True)

    @property
    def emergency_slots_count(self):
        return self.emergency_slots.count()


class ParkingFloor(models.Model):
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='floors')
    floor_name = models.CharField(max_length=50) # e.g. "Ground Level (P1)"
    floor_number = models.IntegerField(default=1)

    class Meta:
        ordering = ['floor_number']

    def __str__(self):
        return f"{self.facility.name} - {self.floor_name}"


class ParkingSlot(models.Model):
    VEHICLE_TYPES = [
        ('compact', 'Compact / Hatchback'),
        ('sedan', 'Standard Sedan'),
        ('suv', 'SUV / Luxury 4x4'),
        ('ev', 'Electric Vehicle (EV)'),
        ('motorcycle', 'Motorcycle / Scooter'),
        ('handicap', 'Accessible / Handicap'),
    ]

    SLOT_STATUS = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Maintenance'),
    ]

    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='slots')
    floor = models.ForeignKey(ParkingFloor, on_delete=models.SET_NULL, null=True, blank=True, related_name='slots')
    slot_number = models.CharField(max_length=15)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES, default='sedan')
    has_ev_charger = models.BooleanField(default=False)
    is_handicap = models.BooleanField(default=False)
    is_emergency_reserved = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=SLOT_STATUS, default='available')
    price_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.00)

    class Meta:
        ordering = ['slot_number']
        unique_together = ('facility', 'slot_number')

    def __str__(self):
        return f"{self.slot_number} ({self.facility.name})"

    @property
    def is_emergency_slot(self):
        return self.is_emergency_reserved


class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed & Paid'),
        ('checked_in', 'Checked In (Parked)'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled & Refunded'),
    ]

    PRIORITY_TIERS = [
        ('P1', 'P1: Ambulance & Critical Medical Emergency'),
        ('P2', 'P2: Urgent Flight Transit / Doctor on Call'),
        ('P3', 'P3: Pre-booked Standard Reservation'),
        ('P4', 'P4: Walk-in / General Queue'),
    ]

    VERIFICATION_STATUSES = [
        ('none', 'Not Applicable'),
        ('pending', 'Pending Document Upload (6-Hour Grace)'),
        ('submitted', 'Document Uploaded (Awaiting Review)'),
        ('verified', 'Verified & Approved'),
        ('rejected', 'Rejected / Invalid Document'),
    ]

    reference_code = models.CharField(max_length=20, unique=True, default=generate_booking_reference, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    
    # Priority & Emergency Dispatch (Binary Min-Heap)
    priority_tier = models.CharField(max_length=10, choices=PRIORITY_TIERS, default='P3')
    is_emergency = models.BooleanField(default=False)
    emergency_type = models.CharField(max_length=50, blank=True) # ambulance, emergency_car, urgent_transit
    verification_document = models.FileField(upload_to='emergency_docs/', null=True, blank=True)
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_STATUSES, default='none')
    document_deadline = models.DateTimeField(null=True, blank=True) # Hospital: created_at + 6 hours
    document_uploaded_at = models.DateTimeField(null=True, blank=True)
    emergency_penalty = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    overstay_penalty = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    penalty_paid = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    penalty_settled = models.BooleanField(default=False)
    penalty_settled_at = models.DateTimeField(null=True, blank=True)
    min_heap_log = models.JSONField(default=dict, blank=True)

    # Guest / Driver info
    guest_name = models.CharField(max_length=100)
    guest_email = models.EmailField()
    guest_phone = models.CharField(max_length=20)
    
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='bookings')
    floor = models.ForeignKey(ParkingFloor, on_delete=models.SET_NULL, null=True, blank=True)
    slot = models.ForeignKey(ParkingSlot, on_delete=models.CASCADE, related_name='bookings')
    
    vehicle_plate = models.CharField(max_length=25)
    vehicle_type = models.CharField(max_length=30, default='sedan')
    vehicle_model = models.CharField(max_length=60, blank=True)
    
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    duration_hours = models.FloatField(default=2.0)
    
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2)
    base_price = models.DecimalField(max_digits=8, decimal_places=2)
    service_fee = models.DecimalField(max_digits=6, decimal_places=2, default=1.50)
    tax_amount = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    qr_data = models.TextField(blank=True)
    qr_image_base64 = models.TextField(blank=True)
    
    cancellation_reason = models.TextField(blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference_code} - {self.guest_name} ({self.facility.name})"

    @property
    def is_active(self):
        return self.status in ['confirmed', 'checked_in']

    @property
    def get_vehicle_type_display(self):
        type_map = {
            'compact': 'Compact / Hatchback',
            'sedan': 'Standard Sedan',
            'suv': 'SUV / Luxury 4x4',
            'ev': 'Electric Vehicle (EV)',
            'motorcycle': 'Motorcycle / Scooter',
            'handicap': 'Accessible / Handicap',
        }
        return type_map.get(self.vehicle_type, self.vehicle_type.title() if self.vehicle_type else 'Sedan')

    @property
    def can_cancel(self):
        if self.status != 'confirmed':
            return False
        # Allow cancellation if current time is before start time or within reasonable window
        return timezone.now() < self.start_time

    @property
    def is_document_overdue(self):
        if self.verification_status == 'pending' and self.document_deadline:
            return timezone.now() > self.document_deadline
        return False

    @property
    def hours_past_deadline(self):
        if self.is_document_overdue:
            import math
            diff = (timezone.now() - self.document_deadline).total_seconds()
            return max(1, math.ceil(diff / 3600.0))
        return 0

    @property
    def calculated_emergency_penalty(self):
        if self.penalty_settled:
            return 0.0
        if self.is_document_overdue:
            return float(self.hours_past_deadline * 200)
        return float(self.emergency_penalty)

    @property
    def hospital_overdue_penalty_amount(self):
        if self.penalty_settled:
            return Decimal('0.00')
        return Decimal(str(self.calculated_emergency_penalty or 0))

    @property
    def overstay_penalty_amount(self):
        if self.penalty_settled:
            return Decimal('0.00')
        if self.overstay_penalty and Decimal(str(self.overstay_penalty)) > Decimal('0.00'):
            return Decimal(str(self.overstay_penalty))
        if self.status == 'checked_in' and timezone.now() > self.end_time:
            from .automations import calculate_booking_overstay
            overstay = calculate_booking_overstay(self)
            if overstay['exceeded_grace']:
                return Decimal(str(overstay['penalty_amount']))
        return Decimal('0.00')

    @property
    def total_outstanding_penalty(self):
        if self.penalty_settled:
            return Decimal('0.00')
        total = self.hospital_overdue_penalty_amount + self.overstay_penalty_amount
        paid = Decimal(str(self.penalty_paid or 0))
        return max(Decimal('0.00'), total - paid)

    @property
    def has_penalty(self):
        return self.total_outstanding_penalty > Decimal('0.00')


class Payment(models.Model):
    STATUS_CHOICES = [
        ('successful', 'Successful'),
        ('pending', 'Pending'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    transaction_id = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    payment_method = models.CharField(max_length=30, default='Credit/Debit Card')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='successful')
    provider = models.CharField(max_length=50, default='ParkEase Secure Pay (Demo/Razorpay Test)')
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_id} - ${self.amount} ({self.status})"


class PenaltyPayment(models.Model):
    PENALTY_TYPES = [
        ('hospital_doc', 'Hospital Document Grace Overdue Penalty (₹200/hr)'),
        ('overstay', 'Facility Overstay Penalty'),
        ('combined', 'Combined Outstanding Penalty'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='penalty_payments')
    penalty_type = models.CharField(max_length=40, choices=PENALTY_TYPES, default='hospital_doc')
    transaction_id = models.CharField(max_length=60, unique=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    payment_method = models.CharField(max_length=50, default='Credit/Debit Card (Instant Demo)')
    status = models.CharField(max_length=20, default='successful')
    receipt_note = models.TextField(blank=True)
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-paid_at']

    def __str__(self):
        return f"Penalty {self.transaction_id} - ₹{self.amount} ({self.booking.reference_code})"


class Review(models.Model):
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.facility.name} ({self.rating}★)"


class Reward(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rewards')
    points = models.IntegerField()
    action = models.CharField(max_length=50) # 'Booking Bonus', 'Redemption', 'Welcome Bonus'
    description = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.points:+d} ({self.action})"


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    facility = models.ForeignKey(ParkingFacility, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'facility')

    def __str__(self):
        return f"{self.user.username} -> {self.facility.name}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Msg from {self.name} - {self.subject}"
