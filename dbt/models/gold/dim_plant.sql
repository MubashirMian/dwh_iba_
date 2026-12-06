-- dim_plant.sql (Manufacturing Plants Dimension)
{{ config(materialized='table') }}

WITH plant_info AS (
    SELECT DISTINCT
        origin_plant_id AS plant_id,
        origin_plant_name AS plant_name,
        origin_plant_gln AS plant_gln
    FROM {{ ref('silver_manufacturer_deliveries') }}
)
SELECT
    ROW_NUMBER() OVER (ORDER BY plant_id) AS plant_sk,
    plant_id,
    plant_name,
    plant_gln,
    CASE
        WHEN plant_id = 'PLT01' THEN 'Northeast'
        WHEN plant_id = 'PLT02' THEN 'Midwest'
        WHEN plant_id = 'PLT03' THEN 'South'
        WHEN plant_id = 'PLT04' THEN 'West'
        ELSE 'Unknown'
    END AS region
FROM plant_info
