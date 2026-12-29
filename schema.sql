-- tables of the farm (the data is invented for the project)
DROP TABLE IF EXISTS operations;
DROP TABLE IF EXISTS parcels;
DROP TABLE IF EXISTS varieties;
CREATE TABLE varieties (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price_dt_kg REAL NOT NULL -- price of 1 kg in dinars
);
CREATE TABLE parcels (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    region TEXT NOT NULL,
    palms INTEGER NOT NULL, -- number of palms
    planted_year INTEGER NOT NULL,
    variety_id INTEGER NOT NULL, -- one variety per parcel
    FOREIGN KEY (variety_id) REFERENCES varieties(id)
);
CREATE TABLE operations (
    id INTEGER PRIMARY KEY,
    parcel_id INTEGER NOT NULL,
    op_date TEXT NOT NULL, -- like 2026-10-15
    type TEXT NOT NULL CHECK (type IN ('pollination', 'fertilization', 'treatment', 'harvest')),
    quantity_kg REAL, -- empty for pollination and treatment
    cost_dt REAL NOT NULL, -- cost in dinars
    FOREIGN KEY (parcel_id) REFERENCES parcels(id)
);