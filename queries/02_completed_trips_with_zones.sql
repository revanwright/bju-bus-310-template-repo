-- One row per completed trip, with pickup and dropoff zone type and city.
-- Airport trip = pickup OR dropoff zone_type is 'airport' (flag built in Python).
SELECT
    t.trip_id,
    t.requested_at,
    t.distance_km,
    t.duration_mins,
    t.base_fare,
    t.surge_multiplier,
    t.total_fare,
    p.zone_type AS pickup_zone_type,
    p.city      AS pickup_city,
    d.zone_type AS dropoff_zone_type,
    d.city      AS dropoff_city
FROM trips t
JOIN locations p ON p.location_id = t.pickup_location_id
JOIN locations d ON d.location_id = t.dropoff_location_id
WHERE t.status = 'completed';
