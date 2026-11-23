
-- schema.sql
-- Jade Tours: personalized travel planning

-- 1. Create destinations table
CREATE TABLE IF NOT EXISTS destinations (
    destination_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    climate TEXT NOT NULL,
    best_season TEXT NOT NULL,
    average_budget REAL NOT NULL
);

-- 2. Create packages table
CREATE TABLE IF NOT EXISTS packages (
    package_id TEXT PRIMARY KEY,
    destination TEXT NOT NULL,
    package_name TEXT NOT NULL,
    duration_days INTEGER NOT NULL,
    price REAL NOT NULL,
    itinerary TEXT NOT NULL,
    season TEXT NOT NULL
);

-- 3. Create change_requests table
CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    package_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

-- 4. Insert destination records
INSERT OR IGNORE INTO destinations
    (destination_id, name, country, climate, best_season, average_budget)
VALUES
    ('D001', 'Bali', 'Indonesia', 'Tropical', 'Summer', 1800.00),
    ('D002', 'Tokyo', 'Japan', 'Temperate', 'Spring', 2200.00),
    ('D003', 'Paris', 'France', 'Mild', 'Spring', 2500.00),
    ('D004', 'Rome', 'Italy', 'Mediterranean', 'Summer', 2300.00),
    ('D005', 'San José', 'Costa Rica', 'Tropical', 'Winter', 1900.00);

-- 5. Insert package records
INSERT OR IGNORE INTO packages
    (package_id, destination, package_name, duration_days, price, itinerary, season)
VALUES
    ('P001', 'Bali', 'Tropical Escape', 7, 1800.00,
     'Beach visits, temple tours, local markets, and a guided cultural experience', 'Summer'),
    ('P002', 'Tokyo', 'Cherry Blossom Experience', 6, 2200.00,
     'Cherry blossom parks, city sightseeing, traditional neighborhoods, and food markets', 'Spring'),
    ('P003', 'Paris', 'Paris City Getaway', 5, 2500.00,
     'Eiffel Tower visit, museum stops, neighborhood walks, and a Seine river cruise', 'Spring'),
    ('P004', 'Rome', 'Italian Summer Adventure', 7, 2300.00,
     'Colosseum visit, historic city tour, local food experiences, and day trips', 'Summer'),
    ('P005', 'San José', 'Costa Rica Nature Retreat', 6, 1900.00,
     'Rainforest excursion, nature walks, wildlife viewing, and local cultural activities', 'Winter');
