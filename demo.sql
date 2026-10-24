-- CSE 412 Phase 2 demo - Cross-Brand Sizing
-- run it inside psql with:  \i demo.sql
-- it stops after every step, just hit Enter to keep going
-- needs schema.sql and data.sql in the same folder + an EMPTY db (start_demo.bat does that)

\pset pager off
\set ECHO none

\echo ''
\echo '=================================================='
\echo '   CSE 412 Phase 2 Demo - Cross-Brand Sizing'
\echo '=================================================='
\prompt 'Enter -> Part 1: create tables' _pause


-- ================= PART 1: schema =================
\echo ''
\echo '========== PART 1: ER -> RELATIONAL (DDL in schema.sql) =========='
\ir schema.sql
\echo ''
\echo '--- each entity in our ER diagram became a table'
\dt
\prompt 'Enter -> look at the main tables' _pause

\echo ''
\echo '--- Brand: one row per clothing brand (PK brand_id)'
\d brand
\echo '--- SizeChart: one size of one brand. Brand 1-to-many SizeChart -> FK brand_id'
\d sizechart
\echo '--- Measurement: the numbers for each size. SizeChart 1-to-many Measurement -> FK size_chart_id'
\d measurement
\prompt 'Enter -> Part 2: insert data' _pause


-- ================= PART 2: data =================
\echo ''
\echo '========== PART 2: FILL THE DB (INSERT statements in data.sql) =========='
\echo '--- data is collected from each brand''s official size chart on their website'
\ir data.sql
\prompt 'Enter -> sample: adidas tops size chart' _pause

\set ECHO queries
\echo ''
\echo '--- adidas tops, rebuilt from our tables (same as the size chart on their website)'
SELECT SizeChart.size_label,
       MAX(CASE WHEN Measurement.measurement_type_id = 1 THEN Measurement.value END) AS chest_min,
       MAX(CASE WHEN Measurement.measurement_type_id = 2 THEN Measurement.value END) AS chest_max,
       MAX(CASE WHEN Measurement.measurement_type_id = 3 THEN Measurement.value END) AS waist_min,
       MAX(CASE WHEN Measurement.measurement_type_id = 4 THEN Measurement.value END) AS waist_max
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
JOIN Measurement ON Measurement.size_chart_id = SizeChart.size_chart_id
WHERE Brand.brand_name = 'adidas' AND SizeChart.category_id = 1
GROUP BY SizeChart.size_chart_id, SizeChart.size_label
ORDER BY SizeChart.size_chart_id;
\prompt 'Enter -> Part 3: queries' _pause


-- ================= PART 3: queries =================
\echo ''
\echo '========== PART 3: QUERIES FOR OUR APP =========='
\echo ''
\echo '--- Q1: which brands run small -> app can tell the user to size up'
SELECT brand_name, website_url
FROM Brand
WHERE fit_tendency = 'Runs small';
\prompt 'Enter -> Q2' _pause

\echo ''
\echo '--- Q2: size charts with their brand name (JOIN, first 10)'
SELECT Brand.brand_name, SizeChart.size_label, SizeChart.size_system
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
ORDER BY SizeChart.size_chart_id
LIMIT 10;
\prompt 'Enter -> Q3' _pause

\echo ''
\echo '--- Q3: how many size charts are tops'
SELECT COUNT(*) AS tops_charts
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
JOIN Category ON SizeChart.category_id = Category.category_id
WHERE Category.category_name = 'Tops';
\prompt 'Enter -> Q4' _pause

\echo ''
\echo '--- Q4: size M at every brand (4-table JOIN) -> shows M is not the same everywhere'
SELECT Brand.brand_name, MeasurementType.measurement_type_name, Measurement.value, Measurement.unit
FROM Measurement
JOIN MeasurementType ON Measurement.measurement_type_id = MeasurementType.measurement_type_id
JOIN SizeChart ON Measurement.size_chart_id = SizeChart.size_chart_id
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
WHERE SizeChart.size_label = 'M'
ORDER BY Brand.brand_name, Measurement.measurement_type_id;
\prompt 'Enter -> Q5' _pause

\echo ''
\echo '--- Q5: number of size charts per brand (GROUP BY) -> how much data we have per brand'
SELECT Brand.brand_name, COUNT(SizeChart.size_chart_id) AS total_charts
FROM Brand
JOIN SizeChart ON Brand.brand_id = SizeChart.brand_id
GROUP BY Brand.brand_name
ORDER BY total_charts DESC;
\prompt 'Enter -> INSERT a new brand' _pause

\echo ''
\echo '--- Q6: INSERT a new brand (Nike), then check the Brand table'
INSERT INTO Brand (brand_id, brand_name, website_url, fit_tendency)
VALUES (4, 'Nike', 'https://www.nike.com', 'True to size');
SELECT * FROM Brand ORDER BY brand_id;
\prompt 'Enter -> UPDATE' _pause

\echo ''
\echo '--- Q7: UPDATE UNIQLO fit tendency, before -> after'
SELECT brand_name, fit_tendency FROM Brand WHERE brand_name = 'UNIQLO';
UPDATE Brand
SET fit_tendency = 'Runs Large'
WHERE brand_name = 'UNIQLO';
SELECT brand_name, fit_tendency FROM Brand WHERE brand_name = 'UNIQLO';
\prompt 'Enter -> DELETE' _pause

\echo ''
\echo '--- Q8: DELETE Nike (it has no size charts, so this is allowed)'
DELETE FROM Brand
WHERE brand_name = 'Nike';
SELECT * FROM Brand ORDER BY brand_id;
\prompt 'Enter -> Q9: foreign key check' _pause

\echo ''
\echo '--- Q9: try deleting Zara, it still has size charts -> FK blocks it (this error is on purpose)'
DELETE FROM Brand WHERE brand_name = 'Zara';
\prompt 'Enter -> Q10: the main app query' _pause

\echo ''
\echo '--- Q10: main thing our app does - chest is 39 in, which top size fits at each brand?'
SELECT Brand.brand_name, SizeChart.size_label
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
JOIN Measurement chest_min ON chest_min.size_chart_id = SizeChart.size_chart_id AND chest_min.measurement_type_id = 1
JOIN Measurement chest_max ON chest_max.size_chart_id = SizeChart.size_chart_id AND chest_max.measurement_type_id = 2
WHERE SizeChart.category_id = 1
  AND 39 BETWEEN chest_min.value AND chest_max.value
ORDER BY Brand.brand_name;

\set ECHO none
\echo ''
\echo '========== end of demo, still in psql for questions =========='
