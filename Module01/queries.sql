SELECT machine, COUNT(*) AS reading_count
FROM readings
GROUP BY machine
ORDER BY machine;

SELECT machine, MAX(vib_rms) AS peak_vibration
FROM readings
GROUP BY machine
ORDER BY machine;
