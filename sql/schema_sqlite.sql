-- Справочник семейств
CREATE TABLE IF NOT EXISTS families (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    family_name TEXT UNIQUE NOT NULL
);

-- Справочник родов
CREATE TABLE IF NOT EXISTS genera (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    genus_name TEXT UNIQUE NOT NULL
);

-- Основная таблица (упрощенная)
CREATE TABLE IF NOT EXISTS fish_species (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sci_name TEXT,
    family_id INTEGER,
    genus_id INTEGER,
    shape_area REAL,
    FOREIGN KEY (family_id) REFERENCES families(id),
    FOREIGN KEY (genus_id) REFERENCES genera(id)
);