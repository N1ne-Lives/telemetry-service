CREATE TABLE IF NOT EXISTS readings (
    unit INTEGER NOT NULL,
    cycle INTEGER NOT NULL,
    op1 REAL,
    op2 REAL,
    op3 REAL,
    s1 REAL,
    s2 REAL,
    s3 REAL,
    s4 REAL,
    s5 REAL,
    s6 REAL,
    s7 REAL,
    s8 REAL,
    s9 REAL,
    s10 REAL,
    s11 REAL,
    s12 REAL,
    s13 REAL,
    s14 REAL,
    s15 REAL,
    s16 REAL,
    s17 REAL,
    s18 REAL,
    s19 REAL,
    s20 REAL,
    s21 REAL,
    PRIMARY KEY (unit, cycle)
);

CREATE TABLE IF NOT EXISTS baselines (
    unit INTEGER NOT NULL,
    sensor TEXT NOT NULL,
    mean REAL,
    std REAL,
    n_cycles INTEGER,
    PRIMARY KEY (unit, sensor)
);