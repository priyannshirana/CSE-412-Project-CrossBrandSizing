CREATE TABLE Brand (
    brand_id INTEGER PRIMARY KEY,
    brand_name VARCHAR(100) NOT NULL,
    website_url VARCHAR(100),
    fit_tendency TEXT
);

CREATE TABLE Category (
    category_id INTEGER PRIMARY KEY,
    category_name VARCHAR(100)
);

CREATE TABLE SizeChart (
    size_chart_id INTEGER PRIMARY KEY,
    gender_or_fit VARCHAR(50),
    size_system VARCHAR(10),
    size_label VARCHAR(10),
    brand_id INTEGER,
    category_id INTEGER,
    fit_review TEXT,
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id),
    FOREIGN KEY (category_id) REFERENCES Category(category_id)
);

CREATE TABLE MeasurementType (
    measurement_type_id INTEGER PRIMARY KEY,
    measurement_type_name VARCHAR(50),
    category_id INT,
    FOREIGN KEY (category_id) REFERENCES Category(category_id)
);

CREATE TABLE Measurement (
    measurement_id INTEGER PRIMARY KEY,
    value NUMERIC(5, 1),
    unit VARCHAR(100),
    measurement_type_id INTEGER,
    size_chart_id INTEGER,
    FOREIGN KEY (measurement_type_id) REFERENCES MeasurementType(measurement_type_id),
    FOREIGN KEY (size_chart_id) REFERENCES SizeChart(size_chart_id)
);

CREATE TABLE AppUser (
    user_key INTEGER PRIMARY KEY,
    user_name VARCHAR(100),
    user_address VARCHAR(200),
    email VARCHAR(255)
);
