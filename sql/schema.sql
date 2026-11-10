
CREATE TABLE IF NOT EXISTS drivers (
    driver_id VARCHAR(100) PRIMARY KEY,
    driver_name VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS constructors (
    constructor_id VARCHAR(100) PRIMARY KEY,
    constructor_name VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS races (
    season INTEGER NOT NULL,
    round INTEGER NOT NULL,

    PRIMARY KEY (season, round)
);

CREATE TABLE IF NOT EXISTS results (
    season INTEGER NOT NULL,
    round INTEGER NOT NULL,
    driver_id VARCHAR(100) NOT NULL,
    constructor_id VARCHAR(100) NOT NULL,
    grid INTEGER NOT NULL,
    position INTEGER NOT NULL,
    points NUMERIC(8,2) NOT NULL,

    PRIMARY KEY (season, round, driver_id),

    FOREIGN KEY (season, round)
        REFERENCES races(season, round),

    FOREIGN KEY (driver_id)
        REFERENCES drivers(driver_id),

    FOREIGN KEY (constructor_id)
        REFERENCES constructors(constructor_id)
);
