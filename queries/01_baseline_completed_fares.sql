-- Baseline check: every completed trip's fare.
-- Expected: 16,827 rows, mean total_fare $35.93, SD $26.44 (SD computed in Python).
SELECT trip_id, total_fare
FROM trips
WHERE status = 'completed';
