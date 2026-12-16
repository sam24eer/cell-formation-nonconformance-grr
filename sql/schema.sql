-- MySQL star schema for the Cell Formation yield / NC dashboard.

CREATE DATABASE IF NOT EXISTS cell_formation;
USE cell_formation;

CREATE TABLE IF NOT EXISTS dim_station (
    station      VARCHAR(16) PRIMARY KEY,
    line         VARCHAR(16),
    commissioned DATE
);

CREATE TABLE IF NOT EXISTS dim_defect (
    defect_code  VARCHAR(16) PRIMARY KEY,
    defect_group VARCHAR(32),
    description  VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS fact_cell (
    cell_id        CHAR(7) PRIMARY KEY,
    shift          INT NOT NULL,
    station        VARCHAR(16) NOT NULL,
    ocv_V          DECIMAL(6,4) NOT NULL,
    capacity_Ah    DECIMAL(6,3) NOT NULL,
    thickness_mm   DECIMAL(6,3) NOT NULL,
    defect_code    VARCHAR(16) NULL,
    is_nc          TINYINT(1) NOT NULL,
    FOREIGN KEY (station)     REFERENCES dim_station(station),
    FOREIGN KEY (defect_code) REFERENCES dim_defect(defect_code)
);

CREATE TABLE IF NOT EXISTS fact_disposition (
    cell_id      CHAR(7) PRIMARY KEY,
    shift        INT NOT NULL,
    station      VARCHAR(16) NOT NULL,
    defect_code  VARCHAR(16) NOT NULL,
    root_cause   VARCHAR(255),
    disposition  VARCHAR(16) NOT NULL,
    action       VARCHAR(32) NOT NULL,
    FOREIGN KEY (cell_id) REFERENCES fact_cell(cell_id)
);

-- Pareto of defect codes
CREATE OR REPLACE VIEW defect_pareto AS
SELECT defect_code, COUNT(*) AS n,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM fact_cell WHERE is_nc = 1), 2) AS pct_of_nc
FROM fact_cell
WHERE is_nc = 1
GROUP BY defect_code
ORDER BY n DESC;

-- Disposition rollup by defect
CREATE OR REPLACE VIEW disposition_by_defect AS
SELECT defect_code, disposition, COUNT(*) AS n
FROM fact_disposition
GROUP BY defect_code, disposition
ORDER BY defect_code, disposition;
