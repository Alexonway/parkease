import qrcode
import io
import base64
from datetime import datetime, timedelta
from django.utils import timezone
from decimal import Decimal

def generate_qr_code_base64(data_text):
    """Generates a high-quality QR code as a base64 encoded PNG data URI."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(data_text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#064e3b", back_color="#ffffff")
    
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

def calculate_parking_quote(facility, slot, start_dt, end_dt, is_emergency=False, priority_tier='P3'):
    """
    Server-side price calculation:
    - Duration in hours (minimum 1 hour)
    - Base rate * multiplier * hours
    - Special Pricing for Emergency Cars:
      * Hospital: Subsidized rate (50% cheaper) for medical emergency / ambulance
      * Airport: Premium rate (50% surcharge) for urgent transit priority
    - Service fee ($1.50)
    - Sales/City tax (8%)
    """
    if start_dt >= end_dt:
        end_dt = start_dt + timedelta(hours=2)
    
    duration_seconds = (end_dt - start_dt).total_seconds()
    duration_hours = max(1.0, round(duration_seconds / 3600.0, 1))
    
    standard_hourly_rate = facility.hourly_rate * (slot.price_multiplier if slot else Decimal('1.00'))
    hourly_rate = standard_hourly_rate
    emergency_rate_label = None
    emergency_discount = Decimal('0.00')
    emergency_surge = Decimal('0.00')

    if is_emergency:
        if facility.is_hospital:
            # Hospital: price less for emergency car / patient transfer (50% subsidy)
            hourly_rate = round(standard_hourly_rate * Decimal('0.50'), 2)
            emergency_discount = round(Decimal(str(duration_hours)) * (standard_hourly_rate - hourly_rate), 2)
            emergency_rate_label = "Hospital Emergency Patient Subsidy (50% Off Base Tariff)"
        elif facility.is_airport:
            # Airport: price high for urgent transit express priority (+50% surcharge)
            hourly_rate = round(standard_hourly_rate * Decimal('1.50'), 2)
            emergency_surge = round(Decimal(str(duration_hours)) * (hourly_rate - standard_hourly_rate), 2)
            emergency_rate_label = "Airport Urgent Transit Express Priority (+50% Surge Tariff)"

    base_price = round(Decimal(str(duration_hours)) * hourly_rate, 2)
    
    service_fee = Decimal('1.50')
    tax_amount = round((base_price + service_fee) * Decimal('0.08'), 2)
    total_price = base_price + service_fee + tax_amount
    
    return {
        'duration_hours': duration_hours,
        'hourly_rate': hourly_rate,
        'base_price': base_price,
        'service_fee': service_fee,
        'tax_amount': tax_amount,
        'total_price': total_price,
        'is_emergency': is_emergency,
        'emergency_rate_label': emergency_rate_label,
        'emergency_discount': emergency_discount,
        'emergency_surge': emergency_surge,
    }
