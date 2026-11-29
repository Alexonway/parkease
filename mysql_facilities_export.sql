-- ====================================================================
-- PARKEASE MYSQL FACILITY EXPORT & SYNC SCRIPT
-- Generated automatically from ParkEase Admin Portal
-- Compatible with MySQL 8.0+
-- Database: ParkEaseDB
-- ====================================================================
USE ParkEaseDB;

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    7, 'IGI Airport Terminal 3 SkyPark Multi-Level Car Parking (MLCP)', 'igi-airport-t3-skypark', 'Parking Deck', 'World-class 24/7 multi-level terminal parking with direct skywalk to T3 departures.',
    'Terminal 3, Indira Gandhi International Airport, Palam', 'New Delhi (Delhi)', 'Delhi NCR', '110037',
    28.556200, 77.100000, 100.00, 600.00, '₹',
    'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', 'The official multi-level automated facility for Delhi International Airport Terminal 3. Equipped with automated number plate recognition (ANPR), flight information display screens, 24/7 CISF security surveillance, and fast EV superchargers.', 1,
    1, 1, 4.90, 428,
    '["Direct Skywalk to T3", "24/7 CISF Security Patrol", "Flight Status Screens", "60kW Fast DC EV Chargers", "Baggage Trolleys Available", "Wheelchair Assistance"]', 1,
    'CCS2 & Bharat DC-001 (60 kW Fast Charge)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    8, 'DLF Mall of India Smart Multi-Deck Garage', 'dlf-mall-of-india-noida', 'Parking Deck', 'Indias largest mall parking deck with automated bay guidance and valet.',
    'Sector 18, Noida Express Highway, Gautam Buddha Nagar', 'Noida (UP)', 'Delhi NCR', '201301',
    28.567700, 77.321100, 50.00, 280.00, '₹',
    'https://images.unsplash.com/photo-1590674899484-d5640e854abe?auto=format&fit=crop&w=1200&q=80', 'A massive 7-tier multi-level parking facility situated at Sector 18 Noida. Features real-time floor availability indicators, premium valet services, direct escalator connectivity into fashion courts, and fast EV chargers.', 0,
    1, 1, 4.80, 356,
    '["7-Level Covered Garage", "Direct Escalator Access to Mall", "Tata Power EV Fast Hub", "Premium Valet Parking", "CCTV High-Definition", "Spacious SUV Bays"]', 1,
    'Tata Power EZ Charge (CCS2 & Type 2)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    9, 'Select CITYWALK & DLF Avenue Underground Deck', 'select-citywalk-saket', 'Parking Deck', 'Luxury underground shopping and dining parking in South Delhi.',
    'A-3, District Centre, Saket, South Delhi', 'South Delhi (Delhi)', 'Delhi NCR', '110017',
    28.528400, 77.218500, 60.00, 350.00, '₹',
    'https://images.unsplash.com/photo-1563720223185-11003d516935?auto=format&fit=crop&w=1200&q=80', 'Underground climate-controlled executive parking serving the premier shopping district of South Delhi. High-clearance bays, 24/7 security marshals, optical QR barrier gates, and complimentary battery jump assistance.', 1,
    1, 1, 4.90, 289,
    '["Climate Controlled Bays", "Contactless QR Boom Gates", "Executive Valet Service", "EV Superchargers", "Wheelchair Friendly Elevators"]', 1,
    'Statiq & Kazam (CCS2 & AC Type 2)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    10, 'AIIMS New Delhi Emergency & OPD Multi-Level Facility', 'aiims-new-delhi-parking', 'Parking Deck', 'Dedicated priority medical parking with stretcher-friendly elevator bays.',
    'Sri Aurobindo Marg, Ansari Nagar East, New Delhi', 'New Delhi (Delhi)', 'Delhi NCR', '110029',
    28.567200, 77.210000, 30.00, 180.00, '₹',
    '/media/facilities/aiims-new-delhi-parking_OIP.webp', 'Designed specifically for patients, doctors, and visitors at the premier All India Institute of Medical Sciences. Clear ambulance corridors, priority handicap access bays, 24/7 security assistance, and immediate emergency clinic access.', 1,
    1, 1, 4.70, 512,
    '["24/7 Emergency Priority Clearance", "Ambulance Free Corridor", "Direct OPD Ramps", "Stretcher Accessible Elevators", "Guarded Round-the-Clock"]', 0,
    'None', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    11, 'Medanta The Medicity Super-Specialty Hospital Deck', 'medanta-the-medicity-gurugram', 'Parking Deck', 'Hassle-free sheltered hospital parking right by the main admission lobby.',
    'CH Bakhtawar Singh Road, Sector 38, Gurugram', 'Gurugram (Haryana)', 'Delhi NCR', '122001',
    28.439300, 77.042500, 40.00, 220.00, '₹',
    'https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=1200&q=80', 'Multi-story modern car parking facility adjacent to Medanta hospital towers. Dedicated patient drop-off lanes, golf-cart transfer shuttles for senior citizens, and quick automated boom barrier exit.', 1,
    1, 0, 4.80, 195,
    '["Senior Citizen Buggy Shuttle", "Covered Multi-Story Shelter", "Emergency Wheelchairs", "24/7 Patient Concierge", "Spacious Bays"]', 1,
    'Jio-bp Pulse (CCS2 50kW)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    12, 'New Delhi Railway Station (NDLS) Ajmeri Gate Executive Parking', 'ndls-ajmeri-gate-parking', 'Parking Deck', 'Guaranteed rail commuter parking steps away from Platform 16 and Airport Express Metro.',
    'Bhavbhuti Marg, Ajmeri Gate Side, New Delhi Railway Station', 'Central Delhi (Delhi)', 'Delhi NCR', '110006',
    28.641500, 77.221000, 40.00, 240.00, '₹',
    'https://images.unsplash.com/photo-1584345604476-8ec5e12e42dd?auto=format&fit=crop&w=1200&q=80', 'Strategically situated on the Ajmeri Gate side of New Delhi Railway Station, providing direct foot-over-bridge access to all 16 platforms and the Orange Line Airport Express Metro. Safe overnight stay with 24/7 security guards.', 1,
    1, 1, 4.60, 640,
    '["Direct Foot-Over-Bridge to Platforms", "Airport Express Metro Link", "24/7 Gated Perimeter", "Pre-paid Coolie & Porter Counter", "Overnight Security"]', 1,
    'EESL Multi-Standard Fast Charger', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    13, 'DLF Cyber Hub & Cyber City Automated Executive Deck', 'dlf-cyber-hub-gurugram', 'Parking Deck', 'Premium corporate hub and fine dining parking with 150kW hyper-chargers.',
    'DLF Cyber City, Phase 2, Sector 24, Gurugram', 'Gurugram (Haryana)', 'Delhi NCR', '122002',
    28.495000, 77.089500, 60.00, 380.00, '₹',
    '/media/facilities/dlf-cyber-hub-gurugram_Screenshot_2026-06-15_195052.png', 'The premier commercial hub of Millennium City. Accommodating executive sedans and electric vehicles with dual-gun 150kW DC hyperchargers, Rapid Metro footbridge integration, and cashless FASTag / QR boom gates.', 1,
    1, 1, 4.90, 382,
    '["150kW Hyper-Fast EV Hub", "Rapid Metro Integrated Bridge", "ANPR Fastag & QR Pass Gate", "Valet Assistance", "24/7 Corporate Security"]', 1,
    'Jio-bp & Fortum (150kW Dual Gun CCS2)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    14, 'Anand Vihar Mega Rail & ISBT Transit Terminal Deck', 'anand-vihar-transit-terminal', 'Parking Deck', 'Integrated eastern gateway parking linking Vande Bharat trains, Blue Line Metro & ISBT.',
    'Anand Vihar Railway Station Complex, Kaushambi Border', 'East Delhi (Delhi)', 'Delhi NCR', '110092',
    28.650200, 77.315500, 35.00, 200.00, '₹',
    '/media/facilities/anand-vihar-transit-terminal_OIP__1_.webp', 'Multi-modal transit parking connecting East Delhi, Ghaziabad, and Noida commuters. Provides sheltered parking bays for both two-wheelers and four-wheelers catching long-distance trains or interstate buses.', 1,
    1, 0, 4.70, 275,
    '["Direct Railway Station Access", "Metro Blue & Pink Line Connection", "24/7 Guarded Guardhouse", "Two-Wheeler & Four-Wheeler Zones", "Touchless Payment"]', 1,
    'Tata Power EZ Charge (CCS2)', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    15, 'Bennett University', 'university-near-the-ghawera-village', 'Parking Deck', '3 Ground level parking',
    'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.', 'Grater noida (UP)', 'Delhi NCR', '201310',
    28.535500, 77.241000, 50.00, 300.00, '₹',
    'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', 'Gate no1, gate no2, gate no 3', 0,
    1, 0, 4.80, 24,
    '["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
    'Type 2 & CCS2 Fast Charge', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    16, 'Bennett University', 'university-near-the-ghawera-village-2', 'Parking Deck', '3 Ground level parking',
    'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.', 'Grater noida (UP)', 'Delhi NCR', '201310',
    28.535500, 77.241000, 50.00, 300.00, '₹',
    '/media/facilities/university-near-the-ghawera-village-2_Campus-Image-2-2-scaled.jpeg', 'Modern multi-level parking facility in Grater noida (UP) with 24/7 CCTV surveillance, automated barrier entry, and high-speed EV charging bays.', 1,
    1, 1, 4.80, 24,
    '["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
    'Type 2 & CCS2 Fast Charge', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);

INSERT INTO ParkingFacilities (
    id, name, slug, category, tagline, address, city, state, postal_code,
    latitude, longitude, hourly_rate, daily_rate, currency, image_url,
    description, is_24_7, is_active, is_featured, rating, review_count,
    amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
) VALUES (
    17, 'dlf mall Vasant Kunj', 'vasant-kunj', 'Parking Deck', '3 Ground level parking',
    '3 Nelson Mandela Road, Vasant Kunj Malls, New Delhi - 110070', 'Delhi', 'Delhi NCR', '110070',
    28.535500, 77.241000, 50.00, 300.00, '₹',
    'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', 'Dlf mall, good for shopping and expences', 0,
    1, 0, 4.80, 24,
    '["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
    'Type 2 & CCS2 Fast Charge', 2
)
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    tagline = VALUES(tagline),
    address = VALUES(address),
    city = VALUES(city),
    latitude = VALUES(latitude),
    longitude = VALUES(longitude),
    hourly_rate = VALUES(hourly_rate),
    daily_rate = VALUES(daily_rate),
    image_url = VALUES(image_url),
    description = VALUES(description),
    is_active = VALUES(is_active),
    amenities_json = VALUES(amenities_json);
