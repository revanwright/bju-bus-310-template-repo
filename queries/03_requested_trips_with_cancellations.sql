-- Every trip request that finished (completed or cancelled), with zone types
-- and who cancelled it, if anyone. In-progress trips are excluded because
-- their outcome is unknown.
SELECT
    t.trip_id,
    t.status,
    p.zone_type AS pickup_zone_type,
    d.zone_type AS dropoff_zone_type,
    p.city      AS pickup_city,
    c.cancelled_by
FROM trips t
JOIN locations p ON p.location_id = t.pickup_location_id
JOIN locations d ON d.location_id = t.dropoff_location_id
LEFT JOIN cancellations c ON c.trip_id = t.trip_id
WHERE t.status IN ('completed', 'cancelled');
