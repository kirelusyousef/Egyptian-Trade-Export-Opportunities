
USE EGYTRADE;

-- =========================================================
-- DISPLAY FORMAT FUNCTION: K / M / B
-- Formats output values only; keep raw numeric values for calculations.
-- =========================================================
DROP FUNCTION IF EXISTS fn_format_kmb;
DELIMITER $$
CREATE FUNCTION fn_format_kmb(p_value DECIMAL(30,6))
RETURNS VARCHAR(50)
DETERMINISTIC
BEGIN
    DECLARE v_abs DECIMAL(30,6);

    IF p_value IS NULL THEN
        RETURN NULL;
    END IF;

    SET v_abs = ABS(p_value);

    IF v_abs >= 1000000000 THEN
        RETURN CONCAT(CAST(ROUND(p_value / 1000000000, 2) AS CHAR), 'B');
    ELSEIF v_abs >= 1000000 THEN
        RETURN CONCAT(CAST(ROUND(p_value / 1000000, 2) AS CHAR), 'M');
    ELSEIF v_abs >= 1000 THEN
        RETURN CONCAT(CAST(ROUND(p_value / 1000, 2) AS CHAR), 'K');
    ELSE
        RETURN CAST(ROUND(p_value, 2) AS CHAR);
    END IF;
END$$
DELIMITER ;





-- =========================================================
-- Question 1: What is the size of the database and how many trade records does it contain?
-- =========================================================

SELECT
    COUNT(*) AS Total_Trade_Records,
    COUNT(DISTINCT Trade_Date) AS Total_Trade_Dates,
    COUNT(DISTINCT c.partnerDesc) AS Total_Countries,
    COUNT(DISTINCT i.Item) AS Total_Products,
    COUNT(DISTINCT fl.flowDesc) AS Trade_Flow_Types,
    MIN(f.Trade_Date) AS First_Trade_Date,
    MAX(f.Trade_Date) AS Last_Trade_Date
FROM fact_egytrade f
LEFT JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
LEFT JOIN Dim_Items i ON f.Item_ID = i.Items_Id
LEFT JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id;



-- =========================================================
-- 2. OVERALL TRADE PERFORMANCE
-- Question 2: What is the total trade value by trade flow?
-- =========================================================

SELECT
    fl.flowDesc AS Trade_Flow,
    COUNT(*) AS Number_Of_Records,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Net_Weight
FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY fl.flowDesc
ORDER BY SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 3: What are the annual totals of imports and exports?
-- =========================================================

SELECT
    YEAR(f.Trade_Date) AS Trade_Year,

fn_format_kmb(SUM(CASE
        WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0
    END)) AS Total_Imports,

fn_format_kmb(SUM(CASE
        WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0
    END)) AS Total_Exports

FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY YEAR(f.Trade_Date)
ORDER BY Trade_Year;

-- =========================================================
-- Question 4: What are the annual growth rates of imports and exports?
-- =========================================================

WITH Annual_Trade AS (
    SELECT
        YEAR(f.Trade_Date) AS Trade_Year,
        SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
            THEN f.primaryValue ELSE 0 END) AS Imports,
        SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
            THEN f.primaryValue ELSE 0 END) AS Exports
    FROM fact_egytrade f
    JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
    GROUP BY YEAR(f.Trade_Date)
),
Trade_Growth AS (
    SELECT
        Trade_Year,
        Imports,
        Exports,
        LAG(Imports) OVER (ORDER BY Trade_Year) AS Previous_Imports,
        LAG(Exports) OVER (ORDER BY Trade_Year) AS Previous_Exports
    FROM Annual_Trade
)
SELECT
    Trade_Year,
    Imports,
    Exports,
    ROUND(
        (Imports - Previous_Imports) /
        NULLIF(Previous_Imports, 0) * 100, 2
    ) AS Import_Growth_Percent,
    ROUND(
        (Exports - Previous_Exports) /
        NULLIF(Previous_Exports, 0) * 100, 2
    ) AS Export_Growth_Percent
FROM Trade_Growth
ORDER BY Trade_Year;

-- =========================================================
-- Question 5: What is the monthly trade trend?
-- =========================================================

SELECT
    DATE_FORMAT(f.Trade_Date, '%Y-%m') AS Trade_Month,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value
FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY
    DATE_FORMAT(f.Trade_Date, '%Y-%m'),
    fl.flowDesc
ORDER BY Trade_Month, Trade_Flow;

-- =========================================================
-- 3. TRADE BALANCE
-- Question 6: Does Egypt have a trade deficit or a trade surplus?
-- =========================================================

SELECT
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)) AS Total_Imports,
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)) AS Total_Exports,
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)
      - SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)) AS Trade_Balance,
    CASE
        WHEN SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
            THEN f.primaryValue ELSE 0 END)
           > SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
            THEN f.primaryValue ELSE 0 END)
            THEN 'Trade Surplus'
        WHEN SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
            THEN f.primaryValue ELSE 0 END)
           < SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
            THEN f.primaryValue ELSE 0 END)
            THEN 'Trade Deficit'
        ELSE 'Balanced Trade'
    END AS Trade_Status
FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id;

-- =========================================================
-- Question 7: What is the export coverage ratio of imports?
-- =========================================================

SELECT
    ROUND(
        SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
            THEN f.primaryValue ELSE 0 END)
        / NULLIF(
            SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
                THEN f.primaryValue ELSE 0 END), 0
        ) * 100,
        2
    ) AS Export_Coverage_Percent
FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id;

-- =========================================================
-- 4. COUNTRY & PARTNER ANALYSIS
-- Question 8: Which countries are Egypt's largest trading partners?
-- =========================================================

SELECT
    c.partnerDesc,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Net_Weight,
    COUNT(*) AS Number_Of_Transactions
FROM fact_egytrade f
JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
GROUP BY c.partnerDesc
ORDER BY SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 9: What are the top 10 countries Egypt imports from?
-- =========================================================

SELECT
    c.partnerDesc,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Import_Value
FROM fact_egytrade f
JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
WHERE LOWER(fl.flowDesc) = 'import'
GROUP BY c.partnerDesc
ORDER BY SUM(f.primaryValue) DESC
LIMIT 10;

-- =========================================================
-- Question 10: What are the top 10 countries Egypt exports to?
-- =========================================================

SELECT
    c.partnerDesc,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Export_Value
FROM fact_egytrade f
JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
WHERE LOWER(fl.flowDesc) = 'export'
GROUP BY c.partnerDesc
ORDER BY SUM(f.primaryValue) DESC
LIMIT 10;

-- =========================================================
-- Question 11: What is the trade volume by region?
-- =========================================================

SELECT
    r.Region,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value,
    COUNT(DISTINCT c.partnerDesc) AS Number_Of_Countries
FROM fact_egytrade f
JOIN Dim_Regions r ON f.Region_ID = r.Region_ID
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
LEFT JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
GROUP BY r.Region, fl.flowDesc
ORDER BY SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 12: What is the trade concentration ratio of the top 5 countries?
-- =========================================================

WITH Country_Trade AS (
    SELECT
        c.partnerDesc AS Country_Name,
        SUM(f.primaryValue) AS Trade_Value
    FROM fact_egytrade f
    JOIN dim_countries c
        ON f.Country_ID = c.Country_Id
    GROUP BY c.partnerDesc
),

Ranked_Countries AS (
    SELECT
        Country_Name,
        Trade_Value,
        ROW_NUMBER() OVER (
            ORDER BY Trade_Value DESC
        ) AS Country_Rank
    FROM Country_Trade
),

Total_Trade AS (
    SELECT
        SUM(Trade_Value) AS Grand_Total
    FROM Country_Trade
)

SELECT
    fn_format_kmb(SUM(rc.Trade_Value)) AS SUM(rc.Trade_Value),
    fn_format_kmb(tt.Grand_Total) AS tt.Grand_Total,

ROUND(
        SUM(rc.Trade_Value) /
        NULLIF(tt.Grand_Total, 0) * 100,
        2
    ) AS Top_5_Concentration_Percent

FROM Ranked_Countries rc
CROSS JOIN Total_Trade tt

WHERE rc.Country_Rank <= 5

GROUP BY tt.Grand_Total;

-- =========================================================
-- 5. PRODUCT ANALYSIS
-- Question 13: Which products are traded the most?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Net_Weight
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item, fl.flowDesc
ORDER BY SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 14: What are the top 10 imported products?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Import_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Import_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Import_Weight
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
WHERE LOWER(fl.flowDesc) = 'import'
GROUP BY i.Item
ORDER BY SUM(f.primaryValue) DESC
LIMIT 10;

-- =========================================================
-- Question 15: What are the top 10 exported products?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Export_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Export_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Export_Weight
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
WHERE LOWER(fl.flowDesc) = 'export'
GROUP BY i.Item
ORDER BY SUM(f.primaryValue) DESC
LIMIT 10;

-- =========================================================
-- Question 16: Which products does Egypt import more than it exports?
-- =========================================================

SELECT
    i.Item AS Product_Name,

fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)) AS Import_Value,

fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)) AS Export_Value,

fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)
    -
    SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)) AS Product_Deficit

FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item
HAVING SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END) > SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)
ORDER BY SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)
    -
    SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END) DESC;

-- =========================================================
-- Question 17: Which products generate a trade surplus?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)) AS Import_Value,
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)) AS Export_Value,
    fn_format_kmb(SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)
    -
    SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)) AS Product_Surplus
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item
HAVING SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END) > SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END)
ORDER BY SUM(CASE WHEN LOWER(fl.flowDesc) = 'export'
        THEN f.primaryValue ELSE 0 END)
    -
    SUM(CASE WHEN LOWER(fl.flowDesc) = 'import'
        THEN f.primaryValue ELSE 0 END) DESC;

-- =========================================================
-- 6. IMPORT DEPENDENCY
-- Question 18: Which countries does Egypt depend on to import each product?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    c.partnerDesc AS Supplying_Country,
    fn_format_kmb(SUM(f.primaryValue)) AS Import_Value,
    fn_format_kmb(SUM(f.netWgt)) AS Imported_Weight
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
WHERE LOWER(fl.flowDesc) = 'import'
GROUP BY i.Item, c.partnerDesc
ORDER BY i.Item, SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 19: What is the largest supplying country for each product?
-- =========================================================

WITH Supplier_Ranking AS (
    SELECT
        i.Item AS Product_Name,
        c.partnerDesc AS Supplying_Country,
        SUM(f.primaryValue) AS Import_Value,
        ROW_NUMBER() OVER (
            PARTITION BY i.Item
            ORDER BY SUM(f.primaryValue) DESC
        ) AS Supplier_Rank
    FROM fact_egytrade f
    JOIN Dim_Items i ON f.Item_ID = i.Items_Id
    JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
    JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
    WHERE LOWER(fl.flowDesc) = 'import'
    GROUP BY i.Item, c.partnerDesc
)
SELECT
    Product_Name,
    Supplying_Country,
    Import_Value
FROM Supplier_Ranking
WHERE Supplier_Rank = 1
ORDER BY Import_Value DESC;

-- =========================================================
-- 7. VALUE, QUANTITY & UNIT PRICE
-- Question 20: What are the average unit price and price per kilogram for each product?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fl.flowDesc AS Trade_Flow,

fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value,
    fn_format_kmb(SUM(f.qty)) AS Total_Quantity,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Net_Weight,

ROUND(
        SUM(f.primaryValue) / NULLIF(SUM(f.qty), 0), 4
    ) AS Weighted_Unit_Price,

ROUND(
        SUM(f.primaryValue) / NULLIF(SUM(f.netWgt), 0), 4
    ) AS Weighted_Kg_Price

FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item, fl.flowDesc
ORDER BY SUM(f.primaryValue) DESC;

-- =========================================================
-- Question 21: Which products have the highest price per kilogram?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fl.flowDesc AS Trade_Flow,
    ROUND(
        SUM(f.primaryValue) / NULLIF(SUM(f.netWgt), 0), 4
    ) AS Weighted_Kg_Price,
    fn_format_kmb(SUM(f.netWgt)) AS Total_Net_Weight
FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item, fl.flowDesc
HAVING SUM(f.netWgt) > 0
ORDER BY Weighted_Kg_Price DESC
LIMIT 20;

-- =========================================================
-- Question 22: What are the average product prices by country?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    c.partnerDesc,
    fl.flowDesc AS Trade_Flow,

ROUND(
        SUM(f.primaryValue) / NULLIF(SUM(f.netWgt), 0), 4
    ) AS Weighted_Kg_Price,

fn_format_kmb(SUM(f.netWgt)) AS Total_Weight

FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item, c.partnerDesc, fl.flowDesc
HAVING SUM(f.netWgt) > 0
ORDER BY Product_Name, Weighted_Kg_Price DESC;

-- =========================================================
-- 8. SEASONALITY & STABILITY
-- Question 23: What is the trade pattern across the months of the year?
-- =========================================================

SELECT
    MONTH(f.Trade_Date) AS Month_Number,
    MONTHNAME(f.Trade_Date) AS Month_Name,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(AVG(f.primaryValue)) AS Average_Trade_Value,
    fn_format_kmb(SUM(f.primaryValue)) AS Total_Trade_Value
FROM fact_egytrade f
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY
    MONTH(f.Trade_Date),
    MONTHNAME(f.Trade_Date),
    fl.flowDesc
ORDER BY Month_Number, Trade_Flow;

-- =========================================================
-- Question 24: What is the coefficient of variation of trade value for each product?
-- =========================================================

SELECT
    i.Item AS Product_Name,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(AVG(f.primaryValue)) AS Average_Trade_Value,
    fn_format_kmb(STDDEV_POP(f.primaryValue)) AS Trade_Value_StdDev,

ROUND(
        STDDEV_POP(f.primaryValue) /
        NULLIF(AVG(f.primaryValue), 0) * 100, 2
    ) AS Coefficient_Of_Variation

FROM fact_egytrade f
JOIN Dim_Items i ON f.Item_ID = i.Items_Id
JOIN Dim_Flow fl ON f.Flow_ID = fl.Flow_Id
GROUP BY i.Item, fl.flowDesc
HAVING AVG(f.primaryValue) > 0
ORDER BY Coefficient_Of_Variation DESC;

-- =========================================================
-- 9. CONCENTRATION & RISK
-- Question 25: What is the trade concentration index among products (HHI)?
-- =========================================================

WITH Product_Share AS (
    SELECT
        i.Item AS Product_Name,
        SUM(f.primaryValue) AS Product_Value
    FROM fact_egytrade f
    JOIN Dim_Items i ON f.Item_ID = i.Items_Id
    GROUP BY i.Item
),
Product_Percentage AS (
    SELECT
        Product_Name,
        Product_Value,
        Product_Value /
        NULLIF(SUM(Product_Value) OVER (), 0) * 100 AS Market_Share
    FROM Product_Share
)
SELECT
    SUM(POWER(Market_Share, 2)) AS Product_HHI
FROM Product_Percentage;

-- =========================================================
-- Question 26: What is the trade concentration index among countries (HHI)?
-- =========================================================

WITH Country_Share AS (
    SELECT
        c.partnerDesc AS Country_Name,
        SUM(f.primaryValue) AS Country_Value
    FROM fact_egytrade f
    JOIN Dim_Countries c ON f.Country_ID = c.Country_Id
    GROUP BY c.partnerDesc
),
Country_Percentage AS (
    SELECT
        Country_Name,
        Country_Value,
        Country_Value /
        NULLIF(SUM(Country_Value) OVER (), 0) * 100 AS Market_Share
    FROM Country_Share
)
SELECT
    SUM(POWER(Market_Share, 2)) AS Country_HHI
FROM Country_Percentage;

-- =========================================================
-- 10. DATA QUALITY
-- Question 27: Are there any missing or zero values in the data?
-- =========================================================

SELECT
    COUNT(*) AS Total_Records,

SUM(CASE WHEN f.Country_ID IS NULL
        THEN 1 ELSE 0 END) AS Missing_Country,

SUM(CASE WHEN f.Item_ID IS NULL
        THEN 1 ELSE 0 END) AS Missing_Product,

SUM(CASE WHEN f.Flow_ID IS NULL
        THEN 1 ELSE 0 END) AS Missing_Trade_Flow,

SUM(CASE WHEN f.Region_ID IS NULL
        THEN 1 ELSE 0 END) AS Missing_Region,

SUM(CASE WHEN f.Trade_Date IS NULL
        THEN 1 ELSE 0 END) AS Missing_Trade_Date,

SUM(CASE WHEN f.primaryValue IS NULL OR f.primaryValue = 0
        THEN 1 ELSE 0 END) AS Missing_Or_Zero_Trade_Value,

SUM(CASE WHEN f.qty IS NULL OR f.qty = 0
        THEN 1 ELSE 0 END) AS Missing_Or_Zero_Quantity,

SUM(CASE WHEN f.netWgt IS NULL OR f.netWgt = 0
        THEN 1 ELSE 0 END) AS Missing_Or_Zero_Weight

FROM fact_egytrade f;

-- =========================================================
-- Question 28: Are there any countries that are not linked to the countries table?
-- =========================================================

SELECT
    f.Country_ID,
    COUNT(*) AS Number_Of_Records
FROM fact_egytrade f
LEFT JOIN Dim_Countries c
    ON f.Country_ID = c.Country_Id
WHERE c.Country_Id IS NULL
GROUP BY f.Country_ID;

-- =========================================================
-- Question 29: Are there any products that are not linked to the products table?
-- =========================================================

SELECT
    f.Item_ID,
    COUNT(*) AS Number_Of_Records
FROM fact_egytrade f
LEFT JOIN Dim_Items i
    ON f.Item_ID = i.Items_Id
WHERE i.Items_Id IS NULL
GROUP BY f.Item_ID;

-- =========================================================
-- Question 30: Are there any records that are not linked to the regions table?
-- =========================================================

SELECT
    f.Country_ID,
    c.partnerDesc,
    COUNT(*) AS Number_Of_Records
FROM fact_egytrade f
LEFT JOIN Dim_Countries c
    ON f.Country_ID = c.Country_Id
LEFT JOIN Dim_Regions r
    ON f.Region_ID = r.Region_ID
WHERE r.Region_ID IS NULL
GROUP BY f.Country_ID, c.partnerDesc;


-- =========================================================
-- 11. ECONOMIC IMPACT ANALYSIS
-- =========================================================

-- ---------------------------------------------------------
-- 11.2 RATE TABLE VALIDATION
-- Date_Rate, Inflation rate, Currency, Exchange rate
-- ---------------------------------------------------------

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'egytrade'
  AND TABLE_NAME = 'Dim_Rate'
ORDER BY ORDINAL_POSITION;

SELECT *
FROM Dim_Rate
ORDER BY Date_Rate
LIMIT 10;


-- ---------------------------------------------------------
-- QUESTION 31
-- EN: What is the monthly relationship between the exchange rate
--     and the value of imports and exports?
-- ---------------------------------------------------------

WITH Monthly_Trade AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Import_Value,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Export_Value
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Rate AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Exchange rate`) AS Exchange_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
),
Joined_Data AS (
    SELECT
        t.Trade_Month,
        t.Import_Value,
        t.Export_Value,
        r.Exchange_Rate
    FROM Monthly_Trade t
    JOIN Monthly_Rate r
        ON t.Trade_Month = r.Trade_Month
),
Correlation_Inputs AS (
    SELECT
        COUNT(*) AS N,
        SUM(Exchange_Rate) AS SX,
        SUM(Exchange_Rate * Exchange_Rate) AS SX2,
        SUM(Import_Value) AS SI,
        SUM(Import_Value * Import_Value) AS SI2,
        SUM(Exchange_Rate * Import_Value) AS SXI,
        SUM(Export_Value) AS SE,
        SUM(Export_Value * Export_Value) AS SE2,
        SUM(Exchange_Rate * Export_Value) AS SXE
    FROM Joined_Data
)
SELECT
    N AS Number_Of_Months,
    ROUND(
        (N * SXI - SX * SI) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SI2 - SI * SI)),
            0
        ), 4
    ) AS Import_Exchange_Correlation,
    ROUND(
        (N * SXE - SX * SE) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SE2 - SE * SE)),
            0
        ), 4
    ) AS Export_Exchange_Correlation
FROM Correlation_Inputs;


-- ---------------------------------------------------------
-- QUESTION 32
-- EN: What is the estimated value of imports in Egyptian pounds?
-- ---------------------------------------------------------

WITH Monthly_Imports AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(f.primaryValue) AS Import_Value_USD
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    WHERE LOWER(fl.flowDesc) = 'import'
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Rate AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Exchange rate`) AS Exchange_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
)
SELECT
    LEFT(t.Trade_Month, 4) AS Trade_Year,
    fn_format_kmb(SUM(t.Import_Value_USD)) AS Imports_USD,
    fn_format_kmb(
        SUM(t.Import_Value_USD * r.Exchange_Rate)
    ) AS Estimated_Imports_EGP
FROM Monthly_Imports t
JOIN Monthly_Rate r
    ON t.Trade_Month = r.Trade_Month
GROUP BY LEFT(t.Trade_Month, 4)
ORDER BY Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 33
-- EN: What is the estimated value of exports in Egyptian pounds?
-- ---------------------------------------------------------

WITH Monthly_Exports AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(f.primaryValue) AS Export_Value_USD
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    WHERE LOWER(fl.flowDesc) = 'export'
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Rate AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Exchange rate`) AS Exchange_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
)
SELECT
    LEFT(t.Trade_Month, 4) AS Trade_Year,
    fn_format_kmb(SUM(t.Export_Value_USD)) AS Exports_USD,
    fn_format_kmb(
        SUM(t.Export_Value_USD * r.Exchange_Rate)
    ) AS Estimated_Exports_EGP
FROM Monthly_Exports t
JOIN Monthly_Rate r
    ON t.Trade_Month = r.Trade_Month
GROUP BY LEFT(t.Trade_Month, 4)
ORDER BY Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 34
-- EN: Which products have the highest estimated import exposure
--     to exchange-rate changes?
-- ---------------------------------------------------------

WITH Product_Imports AS (
    SELECT
        i.Item AS Product_Name,
        SUM(f.primaryValue) AS Import_Value_USD,
        SUM(f.primaryValue * r.`Exchange rate`) AS Import_Value_EGP
    FROM fact_egytrade f
    JOIN Dim_Items i
        ON f.Item_ID = i.Items_Id
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    JOIN Dim_Rate r
        ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
           DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
    WHERE LOWER(fl.flowDesc) = 'import'
    GROUP BY i.Item
)
SELECT
    Product_Name,
    fn_format_kmb(Import_Value_USD) AS Import_Value_USD,
    fn_format_kmb(Import_Value_EGP) AS Estimated_Import_Value_EGP,
    ROUND(
        Import_Value_EGP /
        NULLIF(SUM(Import_Value_EGP) OVER (), 0) * 100,
        2
    ) AS Import_EGP_Share_Percent
FROM Product_Imports
ORDER BY Import_Value_EGP DESC
LIMIT 20;


-- ---------------------------------------------------------
-- QUESTION 35
-- EN: What is the relationship between inflation and imports/exports?
-- ---------------------------------------------------------

WITH Monthly_Trade AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Import_Value,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Export_Value
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Economic AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Inflation rate`) AS Inflation_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
),
Joined_Data AS (
    SELECT
        t.*,
        e.Inflation_Rate
    FROM Monthly_Trade t
    JOIN Monthly_Economic e
        ON t.Trade_Month = e.Trade_Month
),
Correlation_Inputs AS (
    SELECT
        COUNT(*) AS N,
        SUM(Inflation_Rate) AS SX,
        SUM(Inflation_Rate * Inflation_Rate) AS SX2,
        SUM(Import_Value) AS SI,
        SUM(Import_Value * Import_Value) AS SI2,
        SUM(Inflation_Rate * Import_Value) AS SXI,
        SUM(Export_Value) AS SE,
        SUM(Export_Value * Export_Value) AS SE2,
        SUM(Inflation_Rate * Export_Value) AS SXE
    FROM Joined_Data
)
SELECT
    N AS Number_Of_Months,
    ROUND(
        (N * SXI - SX * SI) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SI2 - SI * SI)),
            0
        ), 4
    ) AS Import_Inflation_Correlation,
    ROUND(
        (N * SXE - SX * SE) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SE2 - SE * SE)),
            0
        ), 4
    ) AS Export_Inflation_Correlation
FROM Correlation_Inputs;


-- ---------------------------------------------------------
-- QUESTION 36
-- EN: How did inflation relate to export growth?
-- ---------------------------------------------------------

WITH Monthly_Exports AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(f.primaryValue) AS Export_Value
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    WHERE LOWER(fl.flowDesc) = 'export'
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Growth AS (
    SELECT
        Trade_Month,
        Export_Value,
        LAG(Export_Value) OVER (ORDER BY Trade_Month) AS Previous_Export_Value
    FROM Monthly_Exports
),
Monthly_Economic AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Inflation rate`) AS Inflation_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
)
SELECT
    g.Trade_Month,
    fn_format_kmb(g.Export_Value) AS Export_Value,
    ROUND(
        (g.Export_Value - g.Previous_Export_Value) /
        NULLIF(g.Previous_Export_Value, 0) * 100,
        2
    ) AS Export_Growth_Percent,
    ROUND(e.Inflation_Rate, 2) AS Inflation_Percent
FROM Monthly_Growth g
JOIN Monthly_Economic e
    ON g.Trade_Month = e.Trade_Month
WHERE g.Previous_Export_Value IS NOT NULL
ORDER BY g.Trade_Month;


-- ---------------------------------------------------------
-- QUESTION 37
-- EN: What is the real trade value after adjusting for inflation?
-- ---------------------------------------------------------

WITH Annual_Trade AS (
    SELECT
        YEAR(f.Trade_Date) AS Trade_Year,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue * r.`Exchange rate` ELSE 0 END
        ) AS Imports_EGP,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue * r.`Exchange rate` ELSE 0 END
        ) AS Exports_EGP
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    JOIN Dim_Rate r
        ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
           DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
    GROUP BY YEAR(f.Trade_Date)
),
Annual_Inflation AS (
    SELECT
        YEAR(Date_Rate) AS Trade_Year,
        AVG(`Inflation rate`) / 100 AS Average_Inflation_Rate
    FROM Dim_Rate
    GROUP BY YEAR(Date_Rate)
),
Annual_Index AS (
    SELECT
        Trade_Year,
        Average_Inflation_Rate,
        100 * EXP(
            SUM(LN(1 + Average_Inflation_Rate)) OVER (
                ORDER BY Trade_Year
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            )
            - FIRST_VALUE(LN(1 + Average_Inflation_Rate)) OVER (
                ORDER BY Trade_Year
            )
        ) AS CPI_Index
    FROM Annual_Inflation
)
SELECT
    t.Trade_Year,
    fn_format_kmb(t.Imports_EGP) AS Nominal_Imports_EGP,
    fn_format_kmb(t.Exports_EGP) AS Nominal_Exports_EGP,
    ROUND(a.CPI_Index, 2) AS Approx_CPI_Index_2021_Base_100,
    fn_format_kmb(
        t.Imports_EGP / NULLIF(a.CPI_Index / 100, 0)
    ) AS Real_Imports_EGP_2021_Prices,
    fn_format_kmb(
        t.Exports_EGP / NULLIF(a.CPI_Index / 100, 0)
    ) AS Real_Exports_EGP_2021_Prices
FROM Annual_Trade t
JOIN Annual_Index a
    ON t.Trade_Year = a.Trade_Year
ORDER BY t.Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 38
-- EN: Which years experienced the highest combined exchange-rate,
--     inflation and trade-deficit pressure?
-- ---------------------------------------------------------

WITH Annual_Indicators AS (
    SELECT
        YEAR(r.Date_Rate) AS Trade_Year,
        AVG(r.`Exchange rate`) AS Average_Exchange_Rate,
        AVG(r.`Inflation rate`) AS Average_Inflation_Rate,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Imports_USD,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Exports_USD
    FROM Dim_Rate r
    LEFT JOIN fact_egytrade f
        ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
           DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
    LEFT JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    GROUP BY YEAR(r.Date_Rate)
),
Annual_Changes AS (
    SELECT
        *,
        LAG(Average_Exchange_Rate) OVER (ORDER BY Trade_Year)
            AS Previous_Exchange_Rate
    FROM Annual_Indicators
)
SELECT
    Trade_Year,
    ROUND(Average_Exchange_Rate, 4) AS Average_Exchange_Rate,
    ROUND(Average_Inflation_Rate, 2) AS Inflation_Percent,
    ROUND(
        (Average_Exchange_Rate - Previous_Exchange_Rate) /
        NULLIF(Previous_Exchange_Rate, 0) * 100,
        2
    ) AS Exchange_Rate_Change_Percent,
    fn_format_kmb(Imports_USD) AS Imports_USD,
    fn_format_kmb(Exports_USD) AS Exports_USD,
    fn_format_kmb(Imports_USD - Exports_USD) AS Trade_Deficit_USD
FROM Annual_Changes
ORDER BY Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 39
-- EN: What is the annual estimated import cost in EGP?
-- ---------------------------------------------------------

SELECT
    YEAR(f.Trade_Date) AS Trade_Year,
    fn_format_kmb(SUM(f.primaryValue)) AS Import_Value_USD,
    ROUND(AVG(r.`Exchange rate`), 4) AS Average_Exchange_Rate,
    fn_format_kmb(
        SUM(f.primaryValue * r.`Exchange rate`)
    ) AS Estimated_Import_Cost_EGP
FROM fact_egytrade f
JOIN Dim_Flow fl
    ON f.Flow_ID = fl.Flow_Id
JOIN Dim_Rate r
    ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
       DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
WHERE LOWER(fl.flowDesc) = 'import'
GROUP BY YEAR(f.Trade_Date)
ORDER BY Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 40
-- EN: What is the annual estimated export value in EGP?
-- ---------------------------------------------------------

SELECT
    YEAR(f.Trade_Date) AS Trade_Year,
    fn_format_kmb(SUM(f.primaryValue)) AS Export_Value_USD,
    ROUND(AVG(r.`Exchange rate`), 4) AS Average_Exchange_Rate,
    fn_format_kmb(
        SUM(f.primaryValue * r.`Exchange rate`)
    ) AS Estimated_Export_Value_EGP
FROM fact_egytrade f
JOIN Dim_Flow fl
    ON f.Flow_ID = fl.Flow_Id
JOIN Dim_Rate r
    ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
       DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
WHERE LOWER(fl.flowDesc) = 'export'
GROUP BY YEAR(f.Trade_Date)
ORDER BY Trade_Year;


-- ---------------------------------------------------------
-- QUESTION 41
-- EN: How much of the change in local-currency unit prices
--     is associated with the exchange rate versus USD unit prices?
-- ---------------------------------------------------------

SELECT
    YEAR(f.Trade_Date) AS Trade_Year,
    fl.flowDesc AS Trade_Flow,
    ROUND(
        SUM(f.primaryValue) / NULLIF(SUM(f.qty), 0),
        4
    ) AS Weighted_Unit_Price_USD,
    ROUND(AVG(r.`Exchange rate`), 4) AS Average_Exchange_Rate,
    ROUND(
        SUM(f.primaryValue * r.`Exchange rate`) /
        NULLIF(SUM(f.qty), 0),
        4
    ) AS Estimated_Unit_Price_EGP
FROM fact_egytrade f
JOIN Dim_Flow fl
    ON f.Flow_ID = fl.Flow_Id
JOIN Dim_Rate r
    ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
       DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
WHERE f.qty > 0
GROUP BY YEAR(f.Trade_Date), fl.flowDesc
ORDER BY Trade_Year, Trade_Flow;


-- ---------------------------------------------------------
-- QUESTION 42
-- EN: Which products have the highest import dependency
--     and exchange-rate exposure?
-- ---------------------------------------------------------

WITH Product_Flow AS (
    SELECT
        i.Item AS Product_Name,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Import_Value_USD,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Export_Value_USD,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue * r.`Exchange rate` ELSE 0 END
        ) AS Import_Value_EGP
    FROM fact_egytrade f
    JOIN Dim_Items i
        ON f.Item_ID = i.Items_Id
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    JOIN Dim_Rate r
        ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
           DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
    GROUP BY i.Item
)
SELECT
    Product_Name,
    fn_format_kmb(Import_Value_USD) AS Import_Value_USD,
    fn_format_kmb(Export_Value_USD) AS Export_Value_USD,
    fn_format_kmb(Import_Value_EGP) AS Estimated_Import_Value_EGP,
    ROUND(
        Import_Value_USD /
        NULLIF(Import_Value_USD + Export_Value_USD, 0) * 100,
        2
    ) AS Import_Dependency_Percent
FROM Product_Flow
ORDER BY Import_Dependency_Percent DESC, Import_Value_EGP DESC
LIMIT 30;


-- ---------------------------------------------------------
-- QUESTION 43
-- EN: Which trading partners are most important for imports
--     and exports during exchange-rate volatility?
-- ---------------------------------------------------------

SELECT
    c.partnerDesc AS Country_Name,
    fl.flowDesc AS Trade_Flow,
    fn_format_kmb(SUM(f.primaryValue)) AS Trade_Value_USD,
    fn_format_kmb(
        SUM(f.primaryValue * r.`Exchange rate`)
    ) AS Estimated_Trade_Value_EGP,
    ROUND(AVG(r.`Exchange rate`), 4) AS Average_Exchange_Rate
FROM fact_egytrade f
JOIN Dim_Countries c
    ON f.Country_ID = c.Country_Id
JOIN Dim_Flow fl
    ON f.Flow_ID = fl.Flow_Id
JOIN Dim_Rate r
    ON DATE_FORMAT(f.Trade_Date, '%Y-%m-01') =
       DATE_FORMAT(r.Date_Rate, '%Y-%m-01')
GROUP BY c.partnerDesc, fl.flowDesc
ORDER BY SUM(f.primaryValue * r.`Exchange rate`) DESC
LIMIT 30;


-- ---------------------------------------------------------
-- QUESTION 44
-- EN: What is the correlation between exchange-rate changes
--     and monthly import/export growth?
-- ---------------------------------------------------------

WITH Monthly_Trade AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Import_Value,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Export_Value
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Rate AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Exchange rate`) AS Exchange_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
),
Monthly_Combined AS (
    SELECT
        t.Trade_Month,
        t.Import_Value,
        t.Export_Value,
        r.Exchange_Rate
    FROM Monthly_Trade t
    JOIN Monthly_Rate r
        ON t.Trade_Month = r.Trade_Month
),
Monthly_Changes AS (
    SELECT
        *,
        (Import_Value - LAG(Import_Value) OVER (ORDER BY Trade_Month)) /
            NULLIF(LAG(Import_Value) OVER (ORDER BY Trade_Month), 0)
            AS Import_Growth,
        (Export_Value - LAG(Export_Value) OVER (ORDER BY Trade_Month)) /
            NULLIF(LAG(Export_Value) OVER (ORDER BY Trade_Month), 0)
            AS Export_Growth,
        (Exchange_Rate - LAG(Exchange_Rate) OVER (ORDER BY Trade_Month)) /
            NULLIF(LAG(Exchange_Rate) OVER (ORDER BY Trade_Month), 0)
            AS Exchange_Rate_Change
    FROM Monthly_Combined
),
Correlation_Inputs AS (
    SELECT
        COUNT(*) AS N,
        SUM(Exchange_Rate_Change) AS SX,
        SUM(Exchange_Rate_Change * Exchange_Rate_Change) AS SX2,
        SUM(Import_Growth) AS SI,
        SUM(Import_Growth * Import_Growth) AS SI2,
        SUM(Exchange_Rate_Change * Import_Growth) AS SXI,
        SUM(Export_Growth) AS SE,
        SUM(Export_Growth * Export_Growth) AS SE2,
        SUM(Exchange_Rate_Change * Export_Growth) AS SXE
    FROM Monthly_Changes
    WHERE Exchange_Rate_Change IS NOT NULL
      AND Import_Growth IS NOT NULL
      AND Export_Growth IS NOT NULL
)
SELECT
    N AS Number_Of_Months,
    ROUND(
        (N * SXI - SX * SI) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SI2 - SI * SI)),
            0
        ), 4
    ) AS FX_Change_Import_Growth_Correlation,
    ROUND(
        (N * SXE - SX * SE) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SE2 - SE * SE)),
            0
        ), 4
    ) AS FX_Change_Export_Growth_Correlation
FROM Correlation_Inputs;


-- ---------------------------------------------------------
-- QUESTION 45
-- EN: What is the correlation between inflation changes
--     and monthly import/export growth?
-- ---------------------------------------------------------

WITH Monthly_Trade AS (
    SELECT
        DATE_FORMAT(f.Trade_Date, '%Y-%m-01') AS Trade_Month,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'import'
                 THEN f.primaryValue ELSE 0 END
        ) AS Import_Value,
        SUM(
            CASE WHEN LOWER(fl.flowDesc) = 'export'
                 THEN f.primaryValue ELSE 0 END
        ) AS Export_Value
    FROM fact_egytrade f
    JOIN Dim_Flow fl
        ON f.Flow_ID = fl.Flow_Id
    GROUP BY DATE_FORMAT(f.Trade_Date, '%Y-%m-01')
),
Monthly_Economic AS (
    SELECT
        DATE_FORMAT(Date_Rate, '%Y-%m-01') AS Trade_Month,
        AVG(`Inflation rate`) AS Inflation_Rate
    FROM Dim_Rate
    GROUP BY DATE_FORMAT(Date_Rate, '%Y-%m-01')
),
Monthly_Combined AS (
    SELECT
        t.Trade_Month,
        t.Import_Value,
        t.Export_Value,
        e.Inflation_Rate
    FROM Monthly_Trade t
    JOIN Monthly_Economic e
        ON t.Trade_Month = e.Trade_Month
),
Monthly_Changes AS (
    SELECT
        *,
        (Import_Value - LAG(Import_Value) OVER (ORDER BY Trade_Month)) /
            NULLIF(LAG(Import_Value) OVER (ORDER BY Trade_Month), 0)
            AS Import_Growth,
        (Export_Value - LAG(Export_Value) OVER (ORDER BY Trade_Month)) /
            NULLIF(LAG(Export_Value) OVER (ORDER BY Trade_Month), 0)
            AS Export_Growth,
        Inflation_Rate -
            LAG(Inflation_Rate) OVER (ORDER BY Trade_Month)
            AS Inflation_Change
    FROM Monthly_Combined
),
Correlation_Inputs AS (
    SELECT
        COUNT(*) AS N,
        SUM(Inflation_Change) AS SX,
        SUM(Inflation_Change * Inflation_Change) AS SX2,
        SUM(Import_Growth) AS SI,
        SUM(Import_Growth * Import_Growth) AS SI2,
        SUM(Inflation_Change * Import_Growth) AS SXI,
        SUM(Export_Growth) AS SE,
        SUM(Export_Growth * Export_Growth) AS SE2,
        SUM(Inflation_Change * Export_Growth) AS SXE
    FROM Monthly_Changes
    WHERE Inflation_Change IS NOT NULL
      AND Import_Growth IS NOT NULL
      AND Export_Growth IS NOT NULL
)
SELECT
    N AS Number_Of_Months,
    ROUND(
        (N * SXI - SX * SI) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SI2 - SI * SI)),
            0
        ), 4
    ) AS Inflation_Change_Import_Growth_Correlation,
    ROUND(
        (N * SXE - SX * SE) /
        NULLIF(
            SQRT((N * SX2 - SX * SX) * (N * SE2 - SE * SE)),
            0
        ), 4
    ) AS Inflation_Change_Export_Growth_Correlation
FROM Correlation_Inputs;
