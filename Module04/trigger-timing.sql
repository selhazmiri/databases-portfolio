DROP TRIGGER IF EXISTS trg_vib_alarm;
DROP TRIGGER IF EXISTS trg_vib_before;

BEGIN;

CREATE TRIGGER trg_vib_before
BEFORE INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0
 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO alarm(sensor_id, ts, value, reason)
    VALUES(NEW.sensor_id, NEW.ts, NEW.value,
           'BEFORE vibration over 2.0 mm/s');
END;

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES(2,'2026-03-01 10:00:00',2.8,1);

SELECT COUNT(*) AS reading_visible_in_before
FROM reading
WHERE sensor_id = 2 AND ts = '2026-03-01 10:00:00';

ROLLBACK;

DROP TRIGGER IF EXISTS trg_vib_before;

CREATE TRIGGER trg_vib_alarm
AFTER INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0
 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO alarm(sensor_id, ts, value, reason)
    VALUES(NEW.sensor_id, NEW.ts, NEW.value,
           'vibration over 2.0 mm/s');
END;
