DROP TRIGGER IF EXISTS trg_vib_alarm;
DROP TRIGGER IF EXISTS trg_vib_before;
DROP TRIGGER IF EXISTS trg_probe_after;
DROP TABLE IF EXISTS trigger_probe;

CREATE TABLE trigger_probe(
    timing TEXT NOT NULL,
    sensor_id INTEGER NOT NULL,
    ts TEXT NOT NULL,
    reading_visible INTEGER NOT NULL
);

CREATE TRIGGER trg_vib_before
BEFORE INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0
 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO trigger_probe(timing, sensor_id, ts, reading_visible)
    SELECT 'BEFORE', NEW.sensor_id, NEW.ts, COUNT(*)
    FROM reading
    WHERE sensor_id = NEW.sensor_id AND ts = NEW.ts;
END;

BEGIN;
INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES(2,'2026-03-01 10:00:00',2.8,1);
SELECT * FROM trigger_probe;
ROLLBACK;
DROP TRIGGER trg_vib_before;

CREATE TRIGGER trg_probe_after
AFTER INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0
 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO trigger_probe(timing, sensor_id, ts, reading_visible)
    SELECT 'AFTER', NEW.sensor_id, NEW.ts, COUNT(*)
    FROM reading
    WHERE sensor_id = NEW.sensor_id AND ts = NEW.ts;
END;

BEGIN;
INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES(2,'2026-03-01 10:01:00',2.8,1);
SELECT * FROM trigger_probe;
ROLLBACK;
DROP TRIGGER trg_probe_after;
DROP TABLE trigger_probe;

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
