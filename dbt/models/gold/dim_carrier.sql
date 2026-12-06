-- dim_carrier.sql (Inbound Cold-Chain Carriers Dimension)
{{ config(materialized='table') }}

WITH carriers AS (
    SELECT DISTINCT
        carrier_id,
        carrier_name,
        transport_mode
    FROM {{ ref('silver_manufacturer_deliveries') }}
)
SELECT
    ROW_NUMBER() OVER (ORDER BY carrier_id, transport_mode) AS carrier_sk,
    carrier_id,
    carrier_name,
    transport_mode
FROM carriers
