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

-- Facility: Test Indian MLCP Hub (ID: 1)
IF NOT EXISTS (SELECT 1 FROM ParkingFacilities WHERE slug = N'test-indian-mlcp')
BEGIN
    INSERT INTO ParkingFacilities (
        id, name, slug, category, tagline, address, city, state, postal_code,
        latitude, longitude, hourly_rate, daily_rate, currency, image_url,
        description, is_24_7, is_active, is_featured, rating, review_count,
        amenities_json, ev_charging_available, ev_charger_types, cancellation_hours_before
    ) VALUES (
        1, N'Test Indian MLCP Hub', N'test-indian-mlcp', N'Parking Deck', N'Premium parking in New Delhi (Delhi)',
        N'100 Barakhamba Road', N'New Delhi (Delhi)', N'Delhi NCR', N'110001',
        40.712800, -74.006000, 50.00, 300.00, N'₹',
        N'', N'Secure multi-level parking facility in New Delhi (Delhi) with 24/7 security and fast EV charging.', 1,
        1, 0, 4.80, 24,
        N'[]', 1,
        N'Type 2 & CCS2 Fast Charge', 2
    );
END
ELSE
BEGIN
    UPDATE ParkingFacilities SET
        name = N'Test Indian MLCP Hub',
        tagline = N'Premium parking in New Delhi (Delhi)',
        address = N'100 Barakhamba Road',
        city = N'New Delhi (Delhi)',
        postal_code = N'110001',
        latitude = 40.712800,
        longitude = -74.006000,
        hourly_rate = 50.00,
        daily_rate = 300.00,
        image_url = N'',
        description = N'Secure multi-level parking facility in New Delhi (Delhi) with 24/7 security and fast EV charging.',
        is_24_7 = 1,
        is_active = 1,
        is_featured = 0,
        amenities_json = N'[]',
        ev_charging_available = 1,
        ev_charger_types = N'Type 2 & CCS2 Fast Charge'
    WHERE slug = N'test-indian-mlcp';
END
GO

SET IDENTITY_INSERT ParkingFacilities OFF;
GO
