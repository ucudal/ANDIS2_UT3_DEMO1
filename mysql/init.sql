-- CREATE TABLE data_small (id INT PRIMARY KEY, name VARCHAR(255), value FLOAT);
-- CREATE TABLE data_medium (id INT PRIMARY KEY, name VARCHAR(255), value FLOAT);
-- CREATE TABLE data_large (id INT PRIMARY KEY, name VARCHAR(255), value FLOAT);

-- mysql/init.sql
CREATE DATABASE IF NOT EXISTS integration;
USE integration;

CREATE TABLE IF NOT EXISTS data_small (
    id INT PRIMARY KEY,
    name VARCHAR(255),
    value FLOAT
);

CREATE TABLE IF NOT EXISTS data_medium (
    id INT PRIMARY KEY,
    name VARCHAR(255),
    value FLOAT
);

CREATE TABLE IF NOT EXISTS data_large (
    id INT PRIMARY KEY,
    name VARCHAR(255),
    value FLOAT
);

-- Carga de datos desde CSV
LOAD DATA INFILE '/docker-entrypoint-initdb.d/small.csv'
INTO TABLE data_small
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(id, name, value);

LOAD DATA INFILE '/docker-entrypoint-initdb.d/medium.csv'
INTO TABLE data_medium
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(id, name, value);

LOAD DATA INFILE '/docker-entrypoint-initdb.d/large.csv'
INTO TABLE data_large
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(id, name, value);
