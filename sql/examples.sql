--Example SQL Queries for telemetry-service

--1. Number of engines
SELECT COUNT(DISTINCT unit) AS engines FROM readings;

--2. Five longest engine lifetimes
SELECT unit, MAX(cycle) AS lifetime
FROM readings
GROUP BY unit
ORDER BY lifetime DESC
LIMIT 5;

--3. Baseline mean and std for engine 1, by sensor
SELECT sensor, mean, std
FROM baselines
WHERE unit = 1
ORDER BY CAST(SUBSTR(sensor, 2) AS INTEGER);