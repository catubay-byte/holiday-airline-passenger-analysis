-- Holiday passenger database (SQLite). Load passengers.csv into table 'bookings' first.
-- Lookup table: one row per airline
CREATE TABLE dim_airline AS SELECT DISTINCT airline FROM bookings;
-- Lookup table: one row per route
CREATE TABLE dim_route AS SELECT DISTINCT route FROM bookings;
-- Reusable summary: volume, fare, delay rate and rating per holiday
CREATE VIEW v_holiday AS
SELECT holiday, COUNT(*) AS passengers, ROUND(AVG(fare_php)) AS avg_fare,
       ROUND(100.0*SUM(status='Delayed')/COUNT(*),1) AS delay_pct,   -- share delayed
       ROUND(AVG(rating),2) AS avg_rating
FROM bookings GROUP BY holiday;
