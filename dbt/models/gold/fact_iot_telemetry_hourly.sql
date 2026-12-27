-- fact_iot_telemetry_hourly.sql (Hourly Thermal Exposure & Excursion Fact)
{{ config(materialized='table') }}

WITH hourly AS (
    SELECT
        t.event_hour,
        t.event_date,
        t.device_id,
        MAX(t.asset_type) AS asset_type,
        MAX(t.warehouse_id) AS warehouse_id,
        MAX(t.storage_zone_id) AS storage_zone_id,
        MAX(t.shipment_id) AS shipment_id,
        COUNT(*) AS reading_count,
        ROUND(AVG(t.temperature_c)::NUMERIC, 2) AS avg_temp_c,
        ROUND(MIN(t.temperature_c)::NUMERIC, 2) AS min_temp_c,
        ROUND(MAX(t.temperature_c)::NUMERIC, 2) AS max_temp_c,
        ROUND(AVG(t.relative_humidity_pct)::NUMERIC, 2) AS avg_humidity_pct,
        ROUND(MAX(t.relative_humidity_pct)::NUMERIC, 2) AS max_humidity_pct,
        MAX(t.storage_min_temp_c) AS allowed_min_temp_c,
        MAX(t.storage_max_temp_c) AS allowed_max_temp_c,
        SUM(CASE WHEN t.dynamic_temp_breach_flag THEN 1 ELSE 0 END) AS temp_breach_count,
        SUM(CASE WHEN t.dynamic_humidity_breach_flag THEN 1 ELSE 0 END) AS humidity_breach_count,
        SUM(CASE WHEN t.dynamic_excursion_flag THEN 1 ELSE 0 END) AS excursion_count,
        SUM(CASE WHEN t.door_open_flag THEN 1 ELSE 0 END) AS door_open_count,
        ROUND(MAX(t.shock_g)::NUMERIC, 3) AS max_shock_g,
        ROUND(MIN(t.battery_level_pct)::NUMERIC, 1) AS min_battery_pct,
        ROUND(AVG(t.data_latency_seconds)::NUMERIC, 1) AS avg_latency_seconds,
        SUM(CASE WHEN t.late_arrival_flag THEN 1 ELSE 0 END) AS late_arrival_count
    FROM {{ ref('silver_iot_telemetry') }} t
    GROUP BY t.event_hour, t.event_date, t.device_id
)
SELECT
    (TO_CHAR(h.event_hour AT TIME ZONE 'UTC', 'YYYYMMDDHH24') || '-' || h.device_id) AS telemetry_hour_pk,
    h.event_hour,
    dt.date_key,
    dv.device_sk,
    w.warehouse_sk,
    vh.vehicle_sk,
    c.carrier_sk,
    h.asset_type,
    h.storage_zone_id,
    h.shipment_id,
    h.reading_count,
    h.avg_temp_c,
    h.min_temp_c,
    h.max_temp_c,
    h.avg_humidity_pct,
    h.max_humidity_pct,
    h.allowed_min_temp_c,
    h.allowed_max_temp_c,
    h.temp_breach_count,
    h.humidity_breach_count,
    h.excursion_count,
    (h.excursion_count > 0) AS has_excursion_flag,
    h.door_open_count,
    h.max_shock_g,
    h.min_battery_pct,
    h.avg_latency_seconds,
    h.late_arrival_count
FROM hourly h
JOIN {{ ref('dim_date') }} dt
  ON dt.date_key = TO_CHAR(h.event_date, 'YYYYMMDD')::INT
JOIN {{ ref('dim_device') }} dv
  ON h.device_id = dv.device_id
LEFT JOIN {{ ref('dim_warehouse') }} w
  ON h.warehouse_id = w.warehouse_id
LEFT JOIN {{ ref('dim_vehicle') }} vh
  ON h.device_id = vh.device_id
 AND h.shipment_id = vh.shipment_id
LEFT JOIN {{ ref('dim_carrier') }} c
  ON vh.carrier_id = c.carrier_id
 AND vh.transport_mode = c.transport_mode
