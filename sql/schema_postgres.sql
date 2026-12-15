-- Справочник семейств
CREATE TABLE families (
    id SERIAL PRIMARY KEY,
    family_name VARCHAR(255) UNIQUE NOT NULL
);

-- Справочник родов
CREATE TABLE genera (
    id SERIAL PRIMARY KEY,
    genus_name VARCHAR(255) UNIQUE NOT NULL
);

-- Основная таблица
CREATE TABLE fish_species (
    id SERIAL PRIMARY KEY,
    sci_name TEXT,
    family_id INTEGER REFERENCES families(id),
    genus_id INTEGER REFERENCES genera(id),
    shape_area REAL
);