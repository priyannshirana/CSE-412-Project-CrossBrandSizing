SELECT * FROM Brand;

-- brands that run small
SELECT brand_name, website_url
FROM Brand
WHERE fit_tendency = 'Runs small';

-- show every size chart with its brand name (fit_review is nullable notes per size)
SELECT Brand.brand_name, SizeChart.size_label, SizeChart.size_system, SizeChart.fit_review
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id;

-- AppUser rows including nullable email (no UNIQUE constraint yet)
SELECT user_key, user_name, user_address, email
FROM AppUser
ORDER BY user_key;

-- show size charts for tops only
SELECT Brand.brand_name, SizeChart.size_label, SizeChart.size_system
FROM SizeChart
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
JOIN Category ON SizeChart.category_id = Category.category_id
WHERE Category.category_name = 'Tops';

-- show the measurements for size M
SELECT Brand.brand_name, MeasurementType.measurement_type_name, Measurement.value, Measurement.unit
FROM Measurement
JOIN MeasurementType ON Measurement.measurement_type_id = MeasurementType.measurement_type_id
JOIN SizeChart ON Measurement.size_chart_id = SizeChart.size_chart_id
JOIN Brand ON SizeChart.brand_id = Brand.brand_id
WHERE SizeChart.size_label = 'M';

-- count how many size charts each brand has
SELECT Brand.brand_name, COUNT(SizeChart.size_chart_id) AS total_charts
FROM Brand
JOIN SizeChart ON Brand.brand_id = SizeChart.brand_id
GROUP BY Brand.brand_name;

-- add a new brand
INSERT INTO Brand (brand_id, brand_name, website_url, fit_tendency)
VALUES (4, 'Nike', 'https://www.nike.com', 'True to size');

-- update a brand's fit tendency
UPDATE Brand
SET fit_tendency = 'Runs Large'
WHERE brand_name = 'UNIQLO';

-- delete a brand that has no size charts
DELETE FROM Brand
WHERE brand_name = 'Nike';
