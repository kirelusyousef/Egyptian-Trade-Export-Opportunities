

-- =========================================================
-- 6. PREPROCESSING
-- 
-- =========================================================

-- 6. VALIDATION / 
-- ==========================================

SELECT *
FROM raw_trade_data
LIMIT 10000;

-- ==========================================
-- 7. PREPROCESSING / ا
-- ==========================================

SET SQL_SAFE_UPDATES = 0;

DELETE FROM raw_trade_data
WHERE TRIM(partnerCode) = '0';

DELETE FROM raw_trade_data
WHERE aggrLevel IS NULL OR aggrLevel <> 6;



ALTER TABLE raw_trade_data
    DROP COLUMN freqCode,
    DROP COLUMN refPeriodId,
    DROP COLUMN period,
    DROP COLUMN reporterCode,
    DROP COLUMN reporterISO,
    DROP COLUMN reporterDesc,
    DROP COLUMN partner2Code,
    DROP COLUMN partner2ISO,
    DROP COLUMN partner2Desc,
    DROP COLUMN classificationCode,
    DROP COLUMN classificationSearchCode,
    DROP COLUMN isOriginalClassification,
    DROP COLUMN aggrLevel,
    DROP COLUMN isLeaf,
    DROP COLUMN customsCode,
    DROP COLUMN customsDesc,
    DROP COLUMN mosCode,
    DROP COLUMN motCode,
    DROP COLUMN motDesc,
    DROP COLUMN isQtyEstimated,
    DROP COLUMN altQtyUnitCode,
    DROP COLUMN altQtyUnitAbbr,
    DROP COLUMN altQty,
    DROP COLUMN isAltQtyEstimated,
    DROP COLUMN isNetWgtEstimated,
    DROP COLUMN grossWgt,
    DROP COLUMN isGrossWgtEstimated,
    DROP COLUMN cifvalue,
    DROP COLUMN fobvalue,
    DROP COLUMN legacyEstimationFlag,
    DROP COLUMN isReported,
    DROP COLUMN isAggregate;

ALTER TABLE raw_trade_data
ADD COLUMN H2_Code varchar(2);

UPDATE raw_trade_data
SET H2_Code =
    CASE
        WHEN cmdCode IS NULL OR TRIM(cmdCode) = '' OR TRIM(cmdCode) = '0' THEN NULL
        ELSE LEFT(TRIM(cmdCode),2)
    END;

select * from dim_region
limit 50 ;

ALTER TABLE raw_trade_data
ADD COLUMN Unit_Price DECIMAL(20,6),
ADD COLUMN Kg_Price DECIMAL(20,6);

UPDATE raw_trade_data
SET Unit_Price =
    CASE
        WHEN qty IS NULL OR qty = 0 THEN 0
        ELSE primaryValue / qty
    END;

UPDATE raw_trade_data
SET Kg_Price =
    CASE
        WHEN netWgt IS NULL OR netWgt = 0 THEN 0
        ELSE primaryValue / netWgt
    END;


-- =========================================================
-- 7. BUILD DIMENSION TABLES
-- إنشاء جداول الأبعاد من البيانات الخام
-- =========================================================

-- 7.1 Trade Flow
CREATE TABLE Dim_Flow (
    Flow_Id VARCHAR(20) NOT NULL,
    flowDesc VARCHAR(30) NOT NULL,
    PRIMARY KEY (Flow_Id),
    UNIQUE KEY UQ_Dim_Flow (flowDesc)
);

INSERT INTO Dim_Flow (Flow_Id, flowDesc)
SELECT DISTINCT flowCode, flowDesc
FROM raw_trade_data
WHERE flowCode IS NOT NULL AND TRIM(flowCode) <> ''
  AND flowDesc IS NOT NULL AND TRIM(flowDesc) <> '';

-- 7.2 Countries
CREATE TABLE Dim_Countries (
    Country_Id VARCHAR(20) NOT NULL,
    partnerISO VARCHAR(30),
    partnerDesc VARCHAR(200) NOT NULL,
    Region_ID INT NULL,
    PRIMARY KEY (Country_Id),
    UNIQUE KEY UQ_Dim_Countries_ISO (partnerISO)
);

INSERT INTO Dim_Countries (Country_Id, partnerISO, partnerDesc)
SELECT
    partnerCode,
    MAX(NULLIF(partnerISO, '')) AS partnerISO,
    MAX(partnerDesc) AS partnerDesc
FROM raw_trade_data
WHERE partnerCode IS NOT NULL AND TRIM(partnerCode) <> ''
  AND partnerDesc IS NOT NULL AND TRIM(partnerDesc) <> ''
GROUP BY partnerCode;

-- 7.3 Products
CREATE TABLE Dim_Items (
    Items_Id VARCHAR(30) NOT NULL,
    Item VARCHAR(600) NOT NULL,
    PRIMARY KEY (Items_Id)
);

INSERT INTO Dim_Items (Items_Id, Item)
SELECT cmdCode, MAX(cmdDesc) AS Item
FROM raw_trade_data
WHERE cmdCode IS NOT NULL AND TRIM(cmdCode) <> ''
  AND cmdDesc IS NOT NULL AND TRIM(cmdDesc) <> ''
GROUP BY cmdCode;

-- 7.4 Units
CREATE TABLE Dim_Units (
    Unit_Id VARCHAR(20) NOT NULL,
    Unit_Desc VARCHAR(25) NOT NULL,
    PRIMARY KEY (Unit_Id)
);

INSERT INTO Dim_Units (Unit_Id, Unit_Desc)
SELECT qtyUnitCode, MAX(qtyUnitAbbr) AS Unit_Desc
FROM raw_trade_data
WHERE qtyUnitCode IS NOT NULL AND TRIM(qtyUnitCode) <> ''
  AND qtyUnitAbbr IS NOT NULL AND TRIM(qtyUnitAbbr) <> ''
GROUP BY qtyUnitCode;

UPDATE Dim_Units
SET Unit_Desc = 'UnKnown'
WHERE Unit_Desc = 'N/A';

-- 7.5 Regions: build distinct region dimension from the imported mapping file
CREATE TABLE Dim_Regions (
    Region_ID INT NOT NULL AUTO_INCREMENT,
    Region VARCHAR(100) NOT NULL,
    PRIMARY KEY (Region_ID),
    UNIQUE KEY UQ_Dim_Regions_Region (Region)
);

INSERT INTO Dim_Regions (Region)
SELECT DISTINCT TRIM(Region)
FROM Dim_Region
WHERE Region IS NOT NULL AND TRIM(Region) <> ''
ORDER BY TRIM(Region);

-- Map countries to regions using the CSV mapping table
UPDATE Dim_Countries c
JOIN Dim_Region m
    ON TRIM(c.Country_Id) = TRIM(m.PartnerCode)
JOIN Dim_Regions r
    ON TRIM(m.Region) = TRIM(r.Region)
SET c.Region_ID = r.Region_ID;

-- 7.6 Rename raw table to fact table and rename existing key columns
RENAME TABLE raw_trade_data TO fact_egytrade;

ALTER TABLE fact_egytrade
    RENAME COLUMN id TO Trade_ID,
    RENAME COLUMN flowCode TO Flow_ID,
    RENAME COLUMN cmdCode TO Item_ID,
    RENAME COLUMN partnerCode TO Country_ID,
    RENAME COLUMN qtyUnitCode TO Unit_ID,
    RENAME COLUMN H2_Code TO Category_ID;

-- Add monthly date and rate/region keys
ALTER TABLE fact_egytrade
    ADD COLUMN Trade_Date DATE NULL,
    ADD COLUMN Rate_ID INT NULL,
    ADD COLUMN Region_ID INT NULL;

UPDATE fact_egytrade
SET Trade_Date = STR_TO_DATE(
    CONCAT(refYear, '-', LPAD(refMonth, 2, '0'), '-01'),
    '%Y-%m-%d'
)
WHERE refYear IS NOT NULL AND refMonth IS NOT NULL;

-- Create date dimension from the fact table
CREATE TABLE Dim_Date (
    Trade_Date DATE NOT NULL,
    refYear SMALLINT,
    refMonth TINYINT,
    Month_Name VARCHAR(20),
    Quarter VARCHAR(2),
    PRIMARY KEY (Trade_Date)
);

INSERT INTO Dim_Date (Trade_Date, refYear, refMonth, Month_Name, Quarter)
SELECT DISTINCT
    Trade_Date,
    YEAR(Trade_Date),
    MONTH(Trade_Date),
    MONTHNAME(Trade_Date),
    CONCAT('Q', QUARTER(Trade_Date))
FROM fact_egytrade
WHERE Trade_Date IS NOT NULL;

-- Map the rate key using the monthly date in Dim_Rate
UPDATE fact_egytrade f
JOIN Dim_Rate r
    ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
       DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
SET f.Rate_ID = r.Rate_ID;

-- Map the region key through the country dimension
UPDATE fact_egytrade f
JOIN Dim_Countries c
    ON f.Country_ID = c.Country_Id
SET f.Region_ID = c.Region_ID;

-- Drop descriptive/source columns only after dimensions have been populated
ALTER TABLE fact_egytrade
    DROP COLUMN flowDesc,
    DROP COLUMN cmdDesc,
    DROP COLUMN partnerISO,
    DROP COLUMN partnerDesc,
    DROP COLUMN qtyUnitAbbr,
    DROP COLUMN refYear,
    DROP COLUMN refMonth;


-- =========================================================
-- 8. CREATE RELATIONSHIPS
-- -- =========================================================

ALTER TABLE Dim_Countries
    ADD CONSTRAINT FK_Dim_Countries_Region
    FOREIGN KEY (Region_ID) REFERENCES Dim_Regions (Region_ID);

ALTER TABLE fact_egytrade
    ADD INDEX IDX_Fact_Flow_ID (Flow_ID),
    ADD INDEX IDX_Fact_Country_ID (Country_ID),
    ADD INDEX IDX_Fact_Item_ID (Item_ID),
    ADD INDEX IDX_Fact_Unit_ID (Unit_ID),
    ADD INDEX IDX_Fact_Category_ID (Category_ID),
    ADD INDEX IDX_Fact_Trade_Date (Trade_Date),
    ADD INDEX IDX_Fact_Rate_ID (Rate_ID),
    ADD INDEX IDX_Fact_Region_ID (Region_ID);

ALTER TABLE fact_egytrade
    ADD CONSTRAINT FK_Fact_Flow
        FOREIGN KEY (Flow_ID) REFERENCES Dim_Flow (Flow_Id),
    ADD CONSTRAINT FK_Fact_Country
        FOREIGN KEY (Country_ID) REFERENCES Dim_Countries (Country_Id),
    ADD CONSTRAINT FK_Fact_Item
        FOREIGN KEY (Item_ID) REFERENCES Dim_Items (Items_Id),
    ADD CONSTRAINT FK_Fact_Unit
        FOREIGN KEY (Unit_ID) REFERENCES Dim_Units (Unit_Id),
    ADD CONSTRAINT FK_Fact_Category
        FOREIGN KEY (Category_ID) REFERENCES Dim_Category (Category_Id),
    ADD CONSTRAINT FK_Fact_Date
        FOREIGN KEY (Trade_Date) REFERENCES Dim_Date (Trade_Date),
    ADD CONSTRAINT FK_Fact_Rate
        FOREIGN KEY (Rate_ID) REFERENCES Dim_Rate (Rate_ID),
    ADD CONSTRAINT FK_Fact_Region
        FOREIGN KEY (Region_ID) REFERENCES Dim_Regions (Region_ID);


drop table dim_region ;
    ALTER TABLE Dim_Countries
DROP FOREIGN KEY FK_Dim_Countries_Region;

ALTER TABLE fact_egytrade
    DROP COLUMN typeCode;
ALTER TABLE dim_countries
    DROP COLUMN Region_ID;
-- =========================================================
-- 9. VALIDATE THE FINAL DATA MODEL
-- التحقق من الجداول والعلاقات
-- =========================================================

SELECT TABLE_NAME, TABLE_ROWS
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'EGYTRADE'
ORDER BY TABLE_NAME;

SELECT COUNT(*) AS Total_Fact_Rows FROM fact_egytrade;
SELECT COUNT(*) AS Total_Countries FROM Dim_Countries;
SELECT COUNT(*) AS Total_Products FROM Dim_Items;
SELECT COUNT(*) AS Total_Regions FROM Dim_Regions;
SELECT COUNT(*) AS Total_Rates FROM Dim_Rate;
SELECT COUNT(*) AS Total_Dates FROM Dim_Date;

SELECT *
FROM fact_egytrade
LIMIT 20;


