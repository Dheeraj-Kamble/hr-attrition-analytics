-- HR Analytics Employee Attrition | SQL Server
-- Import employee_attrition_kaggle.csv into dbo.EmployeeAttrition before running these queries.
-- EmployeeNumber is the row identifier; EmployeeCount and StandardHours are constants in this file.

CREATE TABLE dbo.EmployeeAttrition (
    [Age] tinyint NULL,
    [Attrition] varchar(3) NULL,
    [BusinessTravel] varchar(30) NULL,
    [DailyRate] int NULL,
    [Department] varchar(50) NULL,
    [DistanceFromHome] tinyint NULL,
    [Education] tinyint NULL,
    [EducationField] varchar(50) NULL,
    [EmployeeCount] tinyint NULL,
    [EmployeeNumber] int NULL,
    [EnvironmentSatisfaction] tinyint NULL,
    [Gender] varchar(10) NULL,
    [HourlyRate] tinyint NULL,
    [JobInvolvement] tinyint NULL,
    [JobLevel] tinyint NULL,
    [JobRole] varchar(50) NULL,
    [JobSatisfaction] tinyint NULL,
    [MaritalStatus] varchar(15) NULL,
    [MonthlyIncome] int NULL,
    [MonthlyRate] int NULL,
    [NumCompaniesWorked] tinyint NULL,
    [Over18] char(1) NULL,
    [OverTime] varchar(3) NULL,
    [PercentSalaryHike] tinyint NULL,
    [PerformanceRating] tinyint NULL,
    [RelationshipSatisfaction] tinyint NULL,
    [StandardHours] tinyint NULL,
    [StockOptionLevel] tinyint NULL,
    [TotalWorkingYears] tinyint NULL,
    [TrainingTimesLastYear] tinyint NULL,
    [WorkLifeBalance] tinyint NULL,
    [YearsAtCompany] tinyint NULL,
    [YearsInCurrentRole] tinyint NULL,
    [YearsSinceLastPromotion] tinyint NULL,
    [YearsWithCurrManager] tinyint NULL,
    CONSTRAINT PK_EmployeeAttrition PRIMARY KEY ([EmployeeNumber])
);
GO

-- Overall baseline
SELECT
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM dbo.EmployeeAttrition;
GO

-- Overtime comparison; group sizes stay next to the rates.
SELECT
    OverTime,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM dbo.EmployeeAttrition
GROUP BY OverTime
ORDER BY OverTime DESC;
GO

-- Compare overtime inside job role and job level before interpreting the overall gap.
SELECT
    JobRole,
    JobLevel,
    OverTime,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM dbo.EmployeeAttrition
GROUP BY JobRole, JobLevel, OverTime
ORDER BY JobRole, JobLevel, OverTime DESC;
GO

-- Role-level rates, sorted from highest to lowest.
SELECT
    JobRole,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM dbo.EmployeeAttrition
GROUP BY JobRole
ORDER BY AttritionRate DESC, Employees DESC;
GO

-- Age bands use the same cut points as the Python and Power BI views.
WITH AgeGroups AS (
    SELECT CASE
        WHEN Age < 30 THEN '18-29'
        WHEN Age < 40 THEN '30-39'
        WHEN Age < 50 THEN '40-49'
        ELSE '50+'
    END AS AgeBand, Attrition
    FROM dbo.EmployeeAttrition
)
SELECT
    AgeBand,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM AgeGroups
GROUP BY AgeBand
ORDER BY CASE AgeBand WHEN '18-29' THEN 1 WHEN '30-39' THEN 2 WHEN '40-49' THEN 3 ELSE 4 END;
GO

-- Income comparison. The source does not state a currency.
SELECT
    Attrition,
    COUNT(*) AS Employees,
    CAST(AVG(1.0 * MonthlyIncome) AS decimal(12,2)) AS AverageMonthlyIncome
FROM dbo.EmployeeAttrition
GROUP BY Attrition
ORDER BY Attrition DESC;
GO

-- Job satisfaction is an ordinal rating (1 to 4), not a percentage.
SELECT
    JobSatisfaction,
    COUNT(*) AS Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Leavers,
    CAST(1.0 * SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS decimal(6,4)) AS AttritionRate
FROM dbo.EmployeeAttrition
GROUP BY JobSatisfaction
ORDER BY JobSatisfaction;
GO
