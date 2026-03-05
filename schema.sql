CREATE TABLE Skis(ski_id SERIAL PRIMARY KEY, internal_id INTEGER NOT NULL 
UNIQUE, name VARCHAR(100) NOT NULL, grind VARCHAR(100));

CREATE TABLE Tests(test_id SERIAL PRIMARY KEY, test_name VARCHAR(100), 
test_date DATE NOT NULL, location VARCHAR(100) NOT NULL, air_temperature 
NUMERIC(4,1) NOT NULL, snow_temperature NUMERIC(4,1), air_humidity 
NUMERIC(4,1) CHECK(air_humidity BETWEEN 0 AND 100), snow_humidity NUMERIC(4,1)
CHECK(snow_humidity BETWEEN 0 AND 100));

CREATE TABLE Snow_types(snow_type_id SERIAL PRIMARY KEY, name VARCHAR(50) NOT 
NULL UNIQUE);

INSERT INTO snow_types (name) VALUES
('Artificial snow'),
('Transformed snow'),
('New snow'),
('Wet snow'),
('Icy snow'),
('Mixed snow');

ALTER TABLE Tests ADD COLUMN snow_type_id INTEGER NOT NULL, ADD CONSTRAINT 
fk_snow_type FOREIGN KEY(snow_type_id) REFERENCES Snow_types(snow_type_id);

CREATE TABLE Test_results(test_id INTEGER NOT NULL REFERENCES TESTS(test_id) 
ON DELETE CASCADE, ski_id INTEGER REFERENCES Skis(ski_id), rank_position 
INTEGER NOT NULL CHECK(rank_position > 0), PRIMARY KEY(test_id, ski_id));

ALTER TABLE Test_results
DROP CONSTRAINT test_results_ski_id_fkey;

ALTER TABLE Test_results ADD CONSTRAINT test_results_ski_id_fkey FOREIGN KEY (ski_id) REFERENCES Skis(ski_id)
ON DELETE CASCADE;

