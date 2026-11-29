-- ====================================================================
-- PARKEASE SQL SERVER FACILITY EXPORT & SYNC SCRIPT
-- Generated automatically from ParkEase Admin Portal
-- Compatible with Microsoft SQL Server 2025 / Azure Data Studio
-- Database: ParkEaseDB
-- ====================================================================
USE [ParkEaseDB];
GO

SET IDENTITY_INSERT ParkingFacilities ON;
GO

-- Facility: IGI Airport Terminal 3 SkyPark Multi-Level Car Parking (MLCP) (ID: 7)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'igi-airport-t3-skypark')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        7, N'IGI Airport Terminal 3 SkyPark Multi-Level Car Parking (MLCP)', N'igi-airport-t3-skypark', N'Parking Deck', N'World-class 24/7 multi-level terminal parking with direct skywalk to T3 departures.',
        N'Terminal 3, Indira Gandhi International Airport, Palam', N'New Delhi (Delhi)', N'Delhi NCR', N'110037',
        28.556200, 77.100000, 100.00, 600.00, N'₹',
        N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', N'The official multi-level automated facility for Delhi International Airport Terminal 3. Equipped with automated number plate recognition (ANPR), flight information display screens, 24/7 CISF security surveillance, and fast EV superchargers.', 1,
        1, 1, 4.90, 428,
        N'["Direct Skywalk to T3", "24/7 CISF Security Patrol", "Flight Status Screens", "60kW Fast DC EV Chargers", "Baggage Trolleys Available", "Wheelchair Assistance"]', 1,
        N'CCS2 & Bharat DC-001 (60 kW Fast Charge)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'IGI Airport Terminal 3 SkyPark Multi-Level Car Parking (MLCP)',
        tagline = N'World-class 24/7 multi-level terminal parking with direct skywalk to T3 departures.',
        address = N'Terminal 3, Indira Gandhi International Airport, Palam',
        city = N'New Delhi (Delhi)',
        postal_code = N'110037',
        latitude = 28.556200,
        longitude = 77.100000,
        hourly_rate = 100.00,
        daily_rate = 600.00,
        image_url = N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80',
        description = N'The official multi-level automated facility for Delhi International Airport Terminal 3. Equipped with automated number plate recognition (ANPR), flight information display screens, 24/7 CISF security surveillance, and fast EV superchargers.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["Direct Skywalk to T3", "24/7 CISF Security Patrol", "Flight Status Screens", "60kW Fast DC EV Chargers", "Baggage Trolleys Available", "Wheelchair Assistance"]',
        ev_charging_available = 1,
        ev_charger_types = N'CCS2 & Bharat DC-001 (60 kW Fast Charge)'
    WHERE slug = N'igi-airport-t3-skypark';
END
GO

-- Facility: DLF Mall of India Smart Multi-Deck Garage (ID: 8)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'dlf-mall-of-india-noida')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        8, N'DLF Mall of India Smart Multi-Deck Garage', N'dlf-mall-of-india-noida', N'Parking Deck', N'Indias largest mall parking deck with automated bay guidance and valet.',
        N'Sector 18, Noida Express Highway, Gautam Buddha Nagar', N'Noida (UP)', N'Delhi NCR', N'201301',
        28.567700, 77.321100, 50.00, 280.00, N'₹',
        N'https://images.unsplash.com/photo-1590674899484-d5640e854abe?auto=format&fit=crop&w=1200&q=80', N'A massive 7-tier multi-level parking facility situated at Sector 18 Noida. Features real-time floor availability indicators, premium valet services, direct escalator connectivity into fashion courts, and fast EV chargers.', 0,
        1, 1, 4.80, 356,
        N'["7-Level Covered Garage", "Direct Escalator Access to Mall", "Tata Power EV Fast Hub", "Premium Valet Parking", "CCTV High-Definition", "Spacious SUV Bays"]', 1,
        N'Tata Power EZ Charge (CCS2 & Type 2)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'DLF Mall of India Smart Multi-Deck Garage',
        tagline = N'Indias largest mall parking deck with automated bay guidance and valet.',
        address = N'Sector 18, Noida Express Highway, Gautam Buddha Nagar',
        city = N'Noida (UP)',
        postal_code = N'201301',
        latitude = 28.567700,
        longitude = 77.321100,
        hourly_rate = 50.00,
        daily_rate = 280.00,
        image_url = N'https://images.unsplash.com/photo-1590674899484-d5640e854abe?auto=format&fit=crop&w=1200&q=80',
        description = N'A massive 7-tier multi-level parking facility situated at Sector 18 Noida. Features real-time floor availability indicators, premium valet services, direct escalator connectivity into fashion courts, and fast EV chargers.',
        is_24_7 = 0,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["7-Level Covered Garage", "Direct Escalator Access to Mall", "Tata Power EV Fast Hub", "Premium Valet Parking", "CCTV High-Definition", "Spacious SUV Bays"]',
        ev_charging_available = 1,
        ev_charger_types = N'Tata Power EZ Charge (CCS2 & Type 2)'
    WHERE slug = N'dlf-mall-of-india-noida';
END
GO

-- Facility: Select CITYWALK & DLF Avenue Underground Deck (ID: 9)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'select-citywalk-saket')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        9, N'Select CITYWALK & DLF Avenue Underground Deck', N'select-citywalk-saket', N'Parking Deck', N'Luxury underground shopping and dining parking in South Delhi.',
        N'A-3, District Centre, Saket, South Delhi', N'South Delhi (Delhi)', N'Delhi NCR', N'110017',
        28.528400, 77.218500, 60.00, 350.00, N'₹',
        N'https://images.unsplash.com/photo-1563720223185-11003d516935?auto=format&fit=crop&w=1200&q=80', N'Underground climate-controlled executive parking serving the premier shopping district of South Delhi. High-clearance bays, 24/7 security marshals, optical QR barrier gates, and complimentary battery jump assistance.', 1,
        1, 1, 4.90, 289,
        N'["Climate Controlled Bays", "Contactless QR Boom Gates", "Executive Valet Service", "EV Superchargers", "Wheelchair Friendly Elevators"]', 1,
        N'Statiq & Kazam (CCS2 & AC Type 2)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Select CITYWALK & DLF Avenue Underground Deck',
        tagline = N'Luxury underground shopping and dining parking in South Delhi.',
        address = N'A-3, District Centre, Saket, South Delhi',
        city = N'South Delhi (Delhi)',
        postal_code = N'110017',
        latitude = 28.528400,
        longitude = 77.218500,
        hourly_rate = 60.00,
        daily_rate = 350.00,
        image_url = N'https://images.unsplash.com/photo-1563720223185-11003d516935?auto=format&fit=crop&w=1200&q=80',
        description = N'Underground climate-controlled executive parking serving the premier shopping district of South Delhi. High-clearance bays, 24/7 security marshals, optical QR barrier gates, and complimentary battery jump assistance.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["Climate Controlled Bays", "Contactless QR Boom Gates", "Executive Valet Service", "EV Superchargers", "Wheelchair Friendly Elevators"]',
        ev_charging_available = 1,
        ev_charger_types = N'Statiq & Kazam (CCS2 & AC Type 2)'
    WHERE slug = N'select-citywalk-saket';
END
GO

-- Facility: AIIMS New Delhi Emergency & OPD Multi-Level Facility (ID: 10)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'aiims-new-delhi-parking')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        10, N'AIIMS New Delhi Emergency & OPD Multi-Level Facility', N'aiims-new-delhi-parking', N'Parking Deck', N'Dedicated priority medical parking with stretcher-friendly elevator bays.',
        N'Sri Aurobindo Marg, Ansari Nagar East, New Delhi', N'New Delhi (Delhi)', N'Delhi NCR', N'110029',
        28.567200, 77.210000, 30.00, 180.00, N'₹',
        N'/media/facilities/aiims-new-delhi-parking_OIP.webp', N'Designed specifically for patients, doctors, and visitors at the premier All India Institute of Medical Sciences. Clear ambulance corridors, priority handicap access bays, 24/7 security assistance, and immediate emergency clinic access.', 1,
        1, 1, 4.70, 512,
        N'["24/7 Emergency Priority Clearance", "Ambulance Free Corridor", "Direct OPD Ramps", "Stretcher Accessible Elevators", "Guarded Round-the-Clock"]', 0,
        N'None', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'AIIMS New Delhi Emergency & OPD Multi-Level Facility',
        tagline = N'Dedicated priority medical parking with stretcher-friendly elevator bays.',
        address = N'Sri Aurobindo Marg, Ansari Nagar East, New Delhi',
        city = N'New Delhi (Delhi)',
        postal_code = N'110029',
        latitude = 28.567200,
        longitude = 77.210000,
        hourly_rate = 30.00,
        daily_rate = 180.00,
        image_url = N'/media/facilities/aiims-new-delhi-parking_OIP.webp',
        description = N'Designed specifically for patients, doctors, and visitors at the premier All India Institute of Medical Sciences. Clear ambulance corridors, priority handicap access bays, 24/7 security assistance, and immediate emergency clinic access.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["24/7 Emergency Priority Clearance", "Ambulance Free Corridor", "Direct OPD Ramps", "Stretcher Accessible Elevators", "Guarded Round-the-Clock"]',
        ev_charging_available = 0,
        ev_charger_types = N'None'
    WHERE slug = N'aiims-new-delhi-parking';
END
GO

-- Facility: Medanta The Medicity Super-Specialty Hospital Deck (ID: 11)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'medanta-the-medicity-gurugram')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        11, N'Medanta The Medicity Super-Specialty Hospital Deck', N'medanta-the-medicity-gurugram', N'Parking Deck', N'Hassle-free sheltered hospital parking right by the main admission lobby.',
        N'CH Bakhtawar Singh Road, Sector 38, Gurugram', N'Gurugram (Haryana)', N'Delhi NCR', N'122001',
        28.439300, 77.042500, 40.00, 220.00, N'₹',
        N'https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=1200&q=80', N'Multi-story modern car parking facility adjacent to Medanta hospital towers. Dedicated patient drop-off lanes, golf-cart transfer shuttles for senior citizens, and quick automated boom barrier exit.', 1,
        1, 0, 4.80, 195,
        N'["Senior Citizen Buggy Shuttle", "Covered Multi-Story Shelter", "Emergency Wheelchairs", "24/7 Patient Concierge", "Spacious Bays"]', 1,
        N'Jio-bp Pulse (CCS2 50kW)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Medanta The Medicity Super-Specialty Hospital Deck',
        tagline = N'Hassle-free sheltered hospital parking right by the main admission lobby.',
        address = N'CH Bakhtawar Singh Road, Sector 38, Gurugram',
        city = N'Gurugram (Haryana)',
        postal_code = N'122001',
        latitude = 28.439300,
        longitude = 77.042500,
        hourly_rate = 40.00,
        daily_rate = 220.00,
        image_url = N'https://images.unsplash.com/photo-1545454675-3531b543be5d?auto=format&fit=crop&w=1200&q=80',
        description = N'Multi-story modern car parking facility adjacent to Medanta hospital towers. Dedicated patient drop-off lanes, golf-cart transfer shuttles for senior citizens, and quick automated boom barrier exit.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 0,
        amenities_json = N'["Senior Citizen Buggy Shuttle", "Covered Multi-Story Shelter", "Emergency Wheelchairs", "24/7 Patient Concierge", "Spacious Bays"]',
        ev_charging_available = 1,
        ev_charger_types = N'Jio-bp Pulse (CCS2 50kW)'
    WHERE slug = N'medanta-the-medicity-gurugram';
END
GO

-- Facility: New Delhi Railway Station (NDLS) Ajmeri Gate Executive Parking (ID: 12)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'ndls-ajmeri-gate-parking')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        12, N'New Delhi Railway Station (NDLS) Ajmeri Gate Executive Parking', N'ndls-ajmeri-gate-parking', N'Parking Deck', N'Guaranteed rail commuter parking steps away from Platform 16 and Airport Express Metro.',
        N'Bhavbhuti Marg, Ajmeri Gate Side, New Delhi Railway Station', N'Central Delhi (Delhi)', N'Delhi NCR', N'110006',
        28.641500, 77.221000, 40.00, 240.00, N'₹',
        N'https://images.unsplash.com/photo-1584345604476-8ec5e12e42dd?auto=format&fit=crop&w=1200&q=80', N'Strategically situated on the Ajmeri Gate side of New Delhi Railway Station, providing direct foot-over-bridge access to all 16 platforms and the Orange Line Airport Express Metro. Safe overnight stay with 24/7 security guards.', 1,
        1, 1, 4.60, 640,
        N'["Direct Foot-Over-Bridge to Platforms", "Airport Express Metro Link", "24/7 Gated Perimeter", "Pre-paid Coolie & Porter Counter", "Overnight Security"]', 1,
        N'EESL Multi-Standard Fast Charger', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'New Delhi Railway Station (NDLS) Ajmeri Gate Executive Parking',
        tagline = N'Guaranteed rail commuter parking steps away from Platform 16 and Airport Express Metro.',
        address = N'Bhavbhuti Marg, Ajmeri Gate Side, New Delhi Railway Station',
        city = N'Central Delhi (Delhi)',
        postal_code = N'110006',
        latitude = 28.641500,
        longitude = 77.221000,
        hourly_rate = 40.00,
        daily_rate = 240.00,
        image_url = N'https://images.unsplash.com/photo-1584345604476-8ec5e12e42dd?auto=format&fit=crop&w=1200&q=80',
        description = N'Strategically situated on the Ajmeri Gate side of New Delhi Railway Station, providing direct foot-over-bridge access to all 16 platforms and the Orange Line Airport Express Metro. Safe overnight stay with 24/7 security guards.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["Direct Foot-Over-Bridge to Platforms", "Airport Express Metro Link", "24/7 Gated Perimeter", "Pre-paid Coolie & Porter Counter", "Overnight Security"]',
        ev_charging_available = 1,
        ev_charger_types = N'EESL Multi-Standard Fast Charger'
    WHERE slug = N'ndls-ajmeri-gate-parking';
END
GO

-- Facility: DLF Cyber Hub & Cyber City Automated Executive Deck (ID: 13)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'dlf-cyber-hub-gurugram')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        13, N'DLF Cyber Hub & Cyber City Automated Executive Deck', N'dlf-cyber-hub-gurugram', N'Parking Deck', N'Premium corporate hub and fine dining parking with 150kW hyper-chargers.',
        N'DLF Cyber City, Phase 2, Sector 24, Gurugram', N'Gurugram (Haryana)', N'Delhi NCR', N'122002',
        28.495000, 77.089500, 60.00, 380.00, N'₹',
        N'/media/facilities/dlf-cyber-hub-gurugram_Screenshot_2026-06-15_195052.png', N'The premier commercial hub of Millennium City. Accommodating executive sedans and electric vehicles with dual-gun 150kW DC hyperchargers, Rapid Metro footbridge integration, and cashless FASTag / QR boom gates.', 1,
        1, 1, 4.90, 382,
        N'["150kW Hyper-Fast EV Hub", "Rapid Metro Integrated Bridge", "ANPR Fastag & QR Pass Gate", "Valet Assistance", "24/7 Corporate Security"]', 1,
        N'Jio-bp & Fortum (150kW Dual Gun CCS2)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'DLF Cyber Hub & Cyber City Automated Executive Deck',
        tagline = N'Premium corporate hub and fine dining parking with 150kW hyper-chargers.',
        address = N'DLF Cyber City, Phase 2, Sector 24, Gurugram',
        city = N'Gurugram (Haryana)',
        postal_code = N'122002',
        latitude = 28.495000,
        longitude = 77.089500,
        hourly_rate = 60.00,
        daily_rate = 380.00,
        image_url = N'/media/facilities/dlf-cyber-hub-gurugram_Screenshot_2026-06-15_195052.png',
        description = N'The premier commercial hub of Millennium City. Accommodating executive sedans and electric vehicles with dual-gun 150kW DC hyperchargers, Rapid Metro footbridge integration, and cashless FASTag / QR boom gates.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["150kW Hyper-Fast EV Hub", "Rapid Metro Integrated Bridge", "ANPR Fastag & QR Pass Gate", "Valet Assistance", "24/7 Corporate Security"]',
        ev_charging_available = 1,
        ev_charger_types = N'Jio-bp & Fortum (150kW Dual Gun CCS2)'
    WHERE slug = N'dlf-cyber-hub-gurugram';
END
GO

-- Facility: Anand Vihar Mega Rail & ISBT Transit Terminal Deck (ID: 14)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'anand-vihar-transit-terminal')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        14, N'Anand Vihar Mega Rail & ISBT Transit Terminal Deck', N'anand-vihar-transit-terminal', N'Parking Deck', N'Integrated eastern gateway parking linking Vande Bharat trains, Blue Line Metro & ISBT.',
        N'Anand Vihar Railway Station Complex, Kaushambi Border', N'East Delhi (Delhi)', N'Delhi NCR', N'110092',
        28.650200, 77.315500, 35.00, 200.00, N'₹',
        N'/media/facilities/anand-vihar-transit-terminal_OIP__1_.webp', N'Multi-modal transit parking connecting East Delhi, Ghaziabad, and Noida commuters. Provides sheltered parking bays for both two-wheelers and four-wheelers catching long-distance trains or interstate buses.', 1,
        1, 0, 4.70, 275,
        N'["Direct Railway Station Access", "Metro Blue & Pink Line Connection", "24/7 Guarded Guardhouse", "Two-Wheeler & Four-Wheeler Zones", "Touchless Payment"]', 1,
        N'Tata Power EZ Charge (CCS2)', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Anand Vihar Mega Rail & ISBT Transit Terminal Deck',
        tagline = N'Integrated eastern gateway parking linking Vande Bharat trains, Blue Line Metro & ISBT.',
        address = N'Anand Vihar Railway Station Complex, Kaushambi Border',
        city = N'East Delhi (Delhi)',
        postal_code = N'110092',
        latitude = 28.650200,
        longitude = 77.315500,
        hourly_rate = 35.00,
        daily_rate = 200.00,
        image_url = N'/media/facilities/anand-vihar-transit-terminal_OIP__1_.webp',
        description = N'Multi-modal transit parking connecting East Delhi, Ghaziabad, and Noida commuters. Provides sheltered parking bays for both two-wheelers and four-wheelers catching long-distance trains or interstate buses.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 0,
        amenities_json = N'["Direct Railway Station Access", "Metro Blue & Pink Line Connection", "24/7 Guarded Guardhouse", "Two-Wheeler & Four-Wheeler Zones", "Touchless Payment"]',
        ev_charging_available = 1,
        ev_charger_types = N'Tata Power EZ Charge (CCS2)'
    WHERE slug = N'anand-vihar-transit-terminal';
END
GO

-- Facility: Bennett University (ID: 15)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'university-near-the-ghawera-village')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        15, N'Bennett University', N'university-near-the-ghawera-village', N'Parking Deck', N'3 Ground level parking',
        N'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.', N'Grater noida (UP)', N'Delhi NCR', N'201310',
        28.535500, 77.241000, 50.00, 300.00, N'₹',
        N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', N'Gate no1, gate no2, gate no 3', 0,
        1, 0, 4.80, 24,
        N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
        N'Type 2 & CCS2 Fast Charge', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Bennett University',
        tagline = N'3 Ground level parking',
        address = N'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.',
        city = N'Grater noida (UP)',
        postal_code = N'201310',
        latitude = 28.535500,
        longitude = 77.241000,
        hourly_rate = 50.00,
        daily_rate = 300.00,
        image_url = N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80',
        description = N'Gate no1, gate no2, gate no 3',
        is_24_7 = 0,
        is_active = 1,
        is_featured = 0,
        amenities_json = N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]',
        ev_charging_available = 1,
        ev_charger_types = N'Type 2 & CCS2 Fast Charge'
    WHERE slug = N'university-near-the-ghawera-village';
END
GO

-- Facility: Bennett University (ID: 16)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'university-near-the-ghawera-village-2')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        16, N'Bennett University', N'university-near-the-ghawera-village-2', N'Parking Deck', N'3 Ground level parking',
        N'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.', N'Grater noida (UP)', N'Delhi NCR', N'201310',
        28.535500, 77.241000, 50.00, 300.00, N'₹',
        N'/media/facilities/university-near-the-ghawera-village-2_Campus-Image-2-2-scaled.jpeg', N'Modern multi-level parking facility in Grater noida (UP) with 24/7 CCTV surveillance, automated barrier entry, and high-speed EV charging bays.', 1,
        1, 1, 4.80, 24,
        N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
        N'Type 2 & CCS2 Fast Charge', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Bennett University',
        tagline = N'3 Ground level parking',
        address = N'Plot Nos. 8–11, TechZone II, Greater Noida, Uttar Pradesh 201310, India.',
        city = N'Grater noida (UP)',
        postal_code = N'201310',
        latitude = 28.535500,
        longitude = 77.241000,
        hourly_rate = 50.00,
        daily_rate = 300.00,
        image_url = N'/media/facilities/university-near-the-ghawera-village-2_Campus-Image-2-2-scaled.jpeg',
        description = N'Modern multi-level parking facility in Grater noida (UP) with 24/7 CCTV surveillance, automated barrier entry, and high-speed EV charging bays.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 1,
        amenities_json = N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]',
        ev_charging_available = 1,
        ev_charger_types = N'Type 2 & CCS2 Fast Charge'
    WHERE slug = N'university-near-the-ghawera-village-2';
END
GO

-- Facility: dlf mall Vasant Kunj (ID: 17)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'vasant-kunj')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        17, N'dlf mall Vasant Kunj', N'vasant-kunj', N'Parking Deck', N'3 Ground level parking',
        N'3 Nelson Mandela Road, Vasant Kunj Malls, New Delhi - 110070', N'Delhi', N'Delhi NCR', N'110070',
        28.535500, 77.241000, 50.00, 300.00, N'₹',
        N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80', N'Dlf mall, good for shopping and expences', 0,
        1, 0, 4.80, 24,
        N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]', 1,
        N'Type 2 & CCS2 Fast Charge', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'dlf mall Vasant Kunj',
        tagline = N'3 Ground level parking',
        address = N'3 Nelson Mandela Road, Vasant Kunj Malls, New Delhi - 110070',
        city = N'Delhi',
        postal_code = N'110070',
        latitude = 28.535500,
        longitude = 77.241000,
        hourly_rate = 50.00,
        daily_rate = 300.00,
        image_url = N'https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80',
        description = N'Dlf mall, good for shopping and expences',
        is_24_7 = 0,
        is_active = 1,
        is_featured = 0,
        amenities_json = N'["Covered Parking", "24/7 CCTV", "Fast EV Charging", "Valet"]',
        ev_charging_available = 1,
        ev_charger_types = N'Type 2 & CCS2 Fast Charge'
    WHERE slug = N'vasant-kunj';
END
GO

SET IDENTITY_INSERT ParkingFacilities OFF;
GO
