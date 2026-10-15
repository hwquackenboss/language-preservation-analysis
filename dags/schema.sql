DROP SCHEMA IF EXISTS language CASCADE;
CREATE SCHEMA language;
SET SEARCH_PATH TO language;

CREATE TABLE region (
  region_id SERIAL PRIMARY KEY,
  region_name TEXT NOT NULL
);

CREATE TABLE country (
  country_id TEXT PRIMARY KEY,
  country_name TEXT,
  region_id INT REFERENCES region(region_id),
  gdp_pc FLOAT,
  population BIGINT,
  pop_density FLOAT,
  net_migration FLOAT,
  literacy_rate FLOAT,
  phones_per_k FLOAT
);

CREATE TABLE status (
  status_id INT PRIMARY KEY,
  status_name TEXT
);
-- status_id is equivalent to status rank

CREATE TABLE languoid (
  languoid_id TEXT PRIMARY KEY,
  languoid_name TEXT NOT NULL,
  level TEXT NOT NULL,
  parent TEXT REFERENCES languoid(languoid_id) DEFERRABLE INITIALLY DEFERRED,
  iso TEXT,
  latitude NUMERIC CHECK (latitude BETWEEN -90 AND 90),
  longitude NUMERIC CHECK (longitude BETWEEN -180 AND 180)
);

CREATE TABLE language (
  language_id TEXT PRIMARY KEY,
  language_name TEXT,
  family TEXT REFERENCES languoid(languoid_id),
  speaker_count BIGINT,
  endangerment_id INT REFERENCES status(status_id)
);

CREATE TABLE language_country (
  language_id TEXT REFERENCES language(language_id),
  country_id  TEXT REFERENCES country(country_id),
  PRIMARY KEY (language_id, country_id)
);

CREATE TABLE phoneme (
  phoneme_id SERIAL PRIMARY KEY,
  symbol VARCHAR,
  class VARCHAR
);

CREATE TABLE phoneme_language (
  phoneme_language_id SERIAL PRIMARY KEY,
  phoneme_id INT REFERENCES phoneme(phoneme_id),
  language_id VARCHAR REFERENCES language(language_id)
);

CREATE TABLE data_source (
  source_id SERIAL PRIMARY KEY,
  org_name VARCHAR,
  org_url VARCHAR,
  src_url VARCHAR,
  citation VARCHAR
);