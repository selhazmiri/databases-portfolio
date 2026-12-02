PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS report_jobpart;
DROP TABLE IF EXISTS job_part;
DROP TABLE IF EXISTS job;
DROP TABLE IF EXISTS vendor;
DROP TABLE IF EXISTS site_dim;
DROP TABLE IF EXISTS part;
DROP TABLE IF EXISTS machine;
DROP TABLE IF EXISTS flat_jobpart;

CREATE TABLE flat_jobpart (
    job_id      INTEGER,
    machine_id  TEXT,
    site        TEXT,
    technician  TEXT,
    part_no     TEXT,
    part_price  TEXT,
    done_on     TEXT
);

WITH RECURSIVE
    j(n) AS (
        SELECT 1
        UNION ALL
        SELECT n + 1 FROM j WHERE n < 20000
    ),
    p(k) AS (
        SELECT 1
        UNION ALL
        SELECT k + 1 FROM p WHERE k < 10
    )
INSERT INTO flat_jobpart
SELECT n,
       'cnc-' || printf('%02d', (n % 50) + 1),
       CASE (n % 50) WHEN 0 THEN 'Bielefeld' ELSE 'Gütersloh' END,
       'tech-' || (n % 7),
       'P-' || printf('%04d', (k % 40) + 1),
       printf('%.2f', 5 + (k % 40)),
       date('2026-01-01', '+' || (n % 90) || ' days')
FROM j CROSS JOIN p;

CREATE INDEX ix_flat_machine ON flat_jobpart(machine_id);

CREATE TABLE machine(
    machine_id TEXT PRIMARY KEY,
    site TEXT NOT NULL
);

CREATE TABLE part(
    part_no TEXT PRIMARY KEY,
    part_price REAL NOT NULL
);

CREATE TABLE job(
    job_id INTEGER PRIMARY KEY,
    machine_id TEXT NOT NULL REFERENCES machine(machine_id),
    technician TEXT NOT NULL,
    done_on TEXT NOT NULL
);

CREATE TABLE job_part(
    job_id INTEGER NOT NULL REFERENCES job(job_id),
    part_no TEXT NOT NULL REFERENCES part(part_no),
    PRIMARY KEY (job_id, part_no)
);

INSERT INTO machine
SELECT DISTINCT machine_id, site
FROM flat_jobpart;

INSERT INTO part
SELECT DISTINCT part_no, CAST(part_price AS REAL)
FROM flat_jobpart;

INSERT INTO job
SELECT DISTINCT job_id, machine_id, technician, done_on
FROM flat_jobpart;

INSERT INTO job_part
SELECT DISTINCT job_id, part_no
FROM flat_jobpart;

CREATE TABLE vendor(
    part_no TEXT PRIMARY KEY,
    vendor TEXT NOT NULL,
    country TEXT NOT NULL
);

INSERT INTO vendor
SELECT part_no,
       'vendor-' || (rowid % 12),
       CASE rowid % 3 WHEN 0 THEN 'DE' WHEN 1 THEN 'CN' ELSE 'US' END
FROM part
ORDER BY part_no;

CREATE TABLE site_dim(
    site TEXT PRIMARY KEY,
    region TEXT NOT NULL,
    manager TEXT NOT NULL
);

INSERT INTO site_dim
SELECT site,
       'region-' || (row_number() OVER (ORDER BY site) % 5),
       'mgr-' || row_number() OVER (ORDER BY site)
FROM (SELECT DISTINCT site FROM machine);

CREATE TABLE report_jobpart AS
SELECT j.job_id, m.machine_id, m.site, sd.region, j.technician, jp.part_no,
       p.part_price, v.vendor, j.done_on
FROM job j
JOIN machine m ON m.machine_id = j.machine_id
JOIN site_dim sd ON sd.site = m.site
JOIN job_part jp ON jp.job_id = j.job_id
JOIN part p ON p.part_no = jp.part_no
JOIN vendor v ON v.part_no = p.part_no;

CREATE INDEX ix_report_machine ON report_jobpart(machine_id);

SELECT (SELECT COUNT(*) FROM flat_jobpart) AS flat_rows,
       (SELECT COUNT(*) FROM machine) AS machine_rows,
       (SELECT COUNT(*) FROM part) AS part_rows,
       (SELECT COUNT(*) FROM job) AS job_rows,
       (SELECT COUNT(*) FROM job_part) AS job_part_rows,
       (SELECT COUNT(*)
        FROM job j
        JOIN machine m ON m.machine_id = j.machine_id
        JOIN job_part jp ON jp.job_id = j.job_id
        JOIN part p ON p.part_no = jp.part_no) AS normalized_join_rows,
       (SELECT COUNT(*) FROM report_jobpart) AS report_rows,
       (SELECT COUNT(*) FROM pragma_foreign_key_check) AS foreign_key_violations;
