INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES(2,'2026-03-01 09:00:00',2.7,1);

UPDATE reading
SET value = 1.4
WHERE sensor_id = 2
  AND ts = '2026-03-01 09:00:00';

SELECT * FROM alarm;
SELECT * FROM audit;
