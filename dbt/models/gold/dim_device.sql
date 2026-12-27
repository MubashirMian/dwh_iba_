-- dim_device.sql (IoT Sensor Device Dimension)
{{ config(materialized='table') }}

WITH devices AS (
    SELECT
        device_id,
        MAX(device_type) AS device_type,
        MAX(asset_type) AS asset_type,
        MAX(source_stream) AS source_stream,
        MAX(storage_zone_id) AS storage_zone_id,
        MAX(warehouse_id) AS warehouse_id
    FROM {{ ref('silver_iot_telemetry') }}
    GROUP BY device_id
)
SELECT
    ROW_NUMBER() OVER (ORDER BY device_id) AS device_sk,
    device_id,
    device_type,
    asset_type,
    source_stream,
    storage_zone_id,
    warehouse_id
FROM devices
