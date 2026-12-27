-- dim_vehicle.sql (In-Transit Cold-Chain Vehicle / Shipment Asset Dimension)
{{ config(materialized='table') }}

WITH transit_assets AS (
    SELECT DISTINCT
        t.device_id,
        t.shipment_id,
        d.carrier_id,
        d.carrier_name,
        d.transport_mode
    FROM {{ ref('silver_iot_telemetry') }} t
    LEFT JOIN {{ ref('silver_manufacturer_deliveries') }} d
      ON t.shipment_id = d.shipment_id
    WHERE t.asset_type = 'Shipment'
      AND t.shipment_id IS NOT NULL
)
SELECT
    ROW_NUMBER() OVER (ORDER BY device_id, shipment_id) AS vehicle_sk,
    device_id,
    shipment_id,
    COALESCE(carrier_id, 'UNKNOWN') AS carrier_id,
    COALESCE(carrier_name, 'Unknown Carrier') AS carrier_name,
    COALESCE(transport_mode, 'Unknown') AS transport_mode
FROM transit_assets
