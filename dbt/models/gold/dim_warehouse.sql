-- dim_warehouse.sql (Conformed Warehouse Dimension enriched with City/State/Region from Deliveries)
{{ config(materialized='table') }}

WITH wh_base AS (
    SELECT
        warehouse_id,
        MAX(warehouse_name) AS warehouse_name,
        MAX(warehouse_gln) AS warehouse_gln,
        MAX(warehouse_total_capacity_packs) AS warehouse_total_capacity_packs
    FROM {{ ref('silver_warehouse_inventory') }}
    GROUP BY warehouse_id
),
wh_geo AS (
    SELECT
        destination_warehouse_id AS warehouse_id,
        MAX(destination_city) AS city,
        MAX(destination_state) AS state
    FROM {{ ref('silver_manufacturer_deliveries') }}
    GROUP BY destination_warehouse_id
)
SELECT
    ROW_NUMBER() OVER (ORDER BY b.warehouse_id) AS warehouse_sk,
    b.warehouse_id,
    b.warehouse_name,
    b.warehouse_gln,
    COALESCE(g.city, 'Unknown') AS city,
    COALESCE(g.state, 'Unknown') AS state,
    CASE
        WHEN g.state IS NOT NULL THEN {{ state_to_region('g.state') }}
        ELSE 'Unknown'
    END AS region,
    b.warehouse_total_capacity_packs
FROM wh_base b
LEFT JOIN wh_geo g
  ON b.warehouse_id = g.warehouse_id
