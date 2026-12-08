
CREATE DATABASE EGYTRADE
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE EGYTRADE;

-- =========================================================
-- 1. REFERENCE CSV TABLES
-- إنشاء جداول البيانات المرجعية وتحميلها
-- =========================================================

SET GLOBAL local_infile = 1;

CREATE TABLE IF NOT EXISTS Dim_Region (
    PartnerCode VARCHAR(20),
    Country VARCHAR(100),
    ISO3 VARCHAR(20),
    Region VARCHAR(100)
);



-- =========================================
-- 2. Load CSV Data
-- تحميل بيانات ملف CSV
-- =========================================


LOAD DATA LOCAL INFILE 'D:/csv/countries_and_region.csv'
INTO TABLE Dim_Region
CHARACTER SET utf8mb4

FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'

LINES TERMINATED BY '\n'

IGNORE 1 ROWS

(
    @PartnerCode,
    @Country,
    @ISO3,
    @Region
)

SET
    PartnerCode = NULLIF(TRIM(TRAILING '\r' FROM TRIM(@PartnerCode)), ''),
    Country = TRIM(TRAILING '\r' FROM TRIM(@Country)),
    ISO3 = NULLIF(TRIM(TRAILING '\r' FROM TRIM(@ISO3)), ''),
    Region = TRIM(TRAILING '\r' FROM TRIM(@Region));




SELECT *
FROM Dim_Region
LIMIT 50;

-- =============================================
-- 1. Create Dim_Category
-- إنشاء جدول التصنيفات
-- =============================================

CREATE TABLE IF NOT EXISTS Dim_Category (
    Category_Id VARCHAR(2) NOT NULL,
    Category_Name VARCHAR(100),
    PRIMARY KEY (Category_Id)
);

-- =============================================
-- 2. Load CSV Data
-- تحميل بيانات ملف CSV
-- =============================================

USE EGYTRADE;

LOAD DATA LOCAL INFILE 'D:/csv/Dim_Category.csv'
INTO TABLE Dim_Category
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    @Category_Id,
    @Category_Name
)
SET
    Category_Id = TRIM(TRAILING '\r' FROM TRIM(@Category_Id)),
    Category_Name = TRIM(TRAILING '\r' FROM TRIM(@Category_Name));


SELECT *
FROM Dim_Category
LIMIT 50;

-- =============================================
-- 1. Create Dim_Rate
-- إنشاء جدول معدلات التضخم وسعر الصرف
-- =============================================

CREATE TABLE IF NOT EXISTS Dim_Rate (
    Rate_ID INT NOT NULL AUTO_INCREMENT,
    Date_Rate DATE NOT NULL,
    `Inflation rate` DECIMAL(10,4),
    Currency VARCHAR(50),
    `Exchange rate` DECIMAL(15,4),
    PRIMARY KEY (Rate_ID),
    UNIQUE KEY UQ_Date_Rate (Date_Rate)
);

-- =============================================
-- 2. Load CSV Data
-- تحميل بيانات CSV المفصولة بـ Semicolon (;)
-- =============================================

LOAD DATA LOCAL INFILE
'D:/csv/Inflation Rate & Exchange Rates Historical.csv'

INTO TABLE Dim_Rate

CHARACTER SET utf8mb4

FIELDS TERMINATED BY ';'
OPTIONALLY ENCLOSED BY '"'

LINES TERMINATED BY '\r\n'

IGNORE 1 ROWS

(
    @Date_Rate,
    @Inflation_Rate,
    Currency,
    @Exchange_Rate
)

SET
    Date_Rate = STR_TO_DATE(TRIM(@Date_Rate), '%d/%m/%Y'),

    `Inflation rate` =
        CAST(
            REPLACE(TRIM(@Inflation_Rate), '%', '')
            AS DECIMAL(10,4)
        ),

    `Exchange rate` =
        CAST(TRIM(@Exchange_Rate) AS DECIMAL(15,4));


SELECT *
FROM Dim_Rate
LIMIT 50;






-- =========================================================
-- 2. RAW TRADE DATA TABLE
-- إنشاء جدول البيانات الخام
-- =========================================================

CREATE TABLE IF NOT EXISTS raw_trade_data (
   id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
   typeCode VARCHAR(20),
    freqCode VARCHAR(20),
    refPeriodId VARCHAR(30),
    refYear SMALLINT,
    refMonth TINYINT,
    period VARCHAR(20),
    reporterCode VARCHAR(20),
    reporterISO VARCHAR(10),
    reporterDesc VARCHAR(255),
    flowCode VARCHAR(20),
    flowDesc VARCHAR(30),
    partnerCode VARCHAR(20),
    partnerISO VARCHAR(10),
    partnerDesc VARCHAR(255),
    partner2Code VARCHAR(20),
    partner2ISO VARCHAR(10),
    partner2Desc VARCHAR(255),
    classificationCode VARCHAR(30),
    classificationSearchCode VARCHAR(30),
    isOriginalClassification TINYINT,
    cmdCode VARCHAR(30),
    cmdDesc TEXT,
    aggrLevel SMALLINT,
    isLeaf TINYINT,
    customsCode VARCHAR(30),
    customsDesc TEXT,
    mosCode VARCHAR(20),
    motCode VARCHAR(20),
    motDesc VARCHAR(255),
    qtyUnitCode VARCHAR(20),
    qtyUnitAbbr VARCHAR(30),
    qty DECIMAL(24,6),
    isQtyEstimated TINYINT,
    altQtyUnitCode VARCHAR(20),
    altQtyUnitAbbr VARCHAR(30),
    altQty DECIMAL(24,6),
    isAltQtyEstimated TINYINT,
    netWgt DECIMAL(24,6),
    isNetWgtEstimated TINYINT,
    grossWgt DECIMAL(24,6),
    isGrossWgtEstimated TINYINT,
    cifvalue DECIMAL(24,6),
    fobvalue DECIMAL(24,6),
    primaryValue DECIMAL(24,6),
    legacyEstimationFlag VARCHAR(30),
    isReported TINYINT,
    isAggregate TINYINT
) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;


-- =========================================================
-- 4. ENABLE LOCAL INFILE
-- تفعيل تحميل ملفات CSV من الجهاز المحلي
-- =========================================================

SET GLOBAL local_infile = 1;
SHOW GLOBAL VARIABLES LIKE 'local_infile';

-- =========================================================
-- 5. IMPORT DATA 2021-2025
-- تحميل ملفات الواردات والصادرات
-- =========================================================

-- ==========================================
-- 4. IMPORT CSV
-- IMPORT DATA 2021
-- ==========================================

LOAD DATA LOCAL INFILE
'D:/csv/1&2-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
   typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE
'D:/csv/3&4-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
     typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE
'D:/csv/5&6-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE
'D:/csv/7&8-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE
'D:/csv/9&10-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE
'D:/csv/11&12-2021.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

-- =========================
-- IMPORT DATA 2022
-- =========================

LOAD DATA LOCAL INFILE 'D:/csv/1&2-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/3&4-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/5&6-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/7&8-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/9&10-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);


LOAD DATA LOCAL INFILE 'D:/csv/11&12-2022.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);
-- =========================
-- IMPORT DATA 2023
-- =========================

LOAD DATA LOCAL INFILE 'D:/csv/1&2-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/3&4-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/5&6-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/7&8-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/9&10-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/11&12-2023.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

-- =========================
-- IMPORT DATA 2024
-- =========================

LOAD DATA LOCAL INFILE 'D:/csv/1&2-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/3&4-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/5&6-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/7&8-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/9&10-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/11&12-2024.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

-- =========================
-- IMPORT DATA 2025
-- =========================

LOAD DATA LOCAL INFILE 'D:/csv/1&2-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/3&4-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/5&6-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/7&8-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/9&10-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/11&12-2025.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

-- ==========================================
-- 5. EXPORT DATA CSV
-- ==========================================
LOAD DATA LOCAL INFILE 'D:/csv/2021-1.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2021-2.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2022-1.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2022-2.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2023-1.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2023-2.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2024-1.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2024-2.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2025-1.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

LOAD DATA LOCAL INFILE 'D:/csv/2025-2.csv'
INTO TABLE raw_trade_data CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
(
    typeCode,freqCode, refPeriodId, refYear, refMonth, period,
    reporterCode, reporterISO, reporterDesc,
    flowCode, flowDesc,
    partnerCode, partnerISO, partnerDesc,
    partner2Code, partner2ISO, partner2Desc,
    classificationCode, classificationSearchCode, isOriginalClassification,
    cmdCode, cmdDesc, aggrLevel, isLeaf,
    customsCode, customsDesc, mosCode, motCode, motDesc,
    qtyUnitCode, qtyUnitAbbr, qty, isQtyEstimated,
    altQtyUnitCode, altQtyUnitAbbr, altQty, isAltQtyEstimated,
    netWgt, isNetWgtEstimated, grossWgt, isGrossWgtEstimated,
    cifvalue, fobvalue, primaryValue, legacyEstimationFlag,
    isReported, isAggregate
);

