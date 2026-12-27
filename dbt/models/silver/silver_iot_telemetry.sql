-- silver_iot_telemetry.sql (Cleaned IoT telemetry with dynamic range validation)
{{ config(materialized='view') }}

WITH raw_iot AS (
    SELECT
        NULLIF(TRIM(sensorreadingid), '') AS sensor_reading_id,
        NULLIF(TRIM(deviceid), '') AS device_id,
        NULLIF(TRIM(devicetype), '') AS device_type,
        NULLIF(TRIM(assettype), '') AS asset_type,
        NULLIF(TRIM(shipmentid), '') AS shipment_id,
        NULLIF(TRIM(sscc18), '') AS sscc18,
        NULLIF(TRIM(warehouseid), '') AS warehouse_id,
        NULLIF(TRIM(storagezoneid), '') AS storage_zone_id,
        eventtimestamputc::TIMESTAMPTZ AS event_ts,
        ingestiontimestamputc::TIMESTAMPTZ AS ingestion_ts,
        DATE_TRUNC('hour', eventtimestamputc::TIMESTAMPTZ) AS event_hour,
        (eventtimestamputc::TIMESTAMPTZ AT TIME ZONE 'UTC')::DATE AS event_date,
        NULLIF(TRIM(eventsequencenumber), '')::BIGINT AS event_sequence_number,
        NULLIF(TRIM(temperaturec), '')::DOUBLE PRECISION AS temperature_c,
        NULLIF(TRIM(relativehumiditypct), '')::DOUBLE PRECISION AS relative_humidity_pct,
        NULLIF(TRIM(latitude), '')::DOUBLE PRECISION AS latitude,
        NULLIF(TRIM(longitude), '')::DOUBLE PRECISION AS longitude,
        (UPPER(TRIM(dooropenflag)) = 'Y') AS door_open_flag,
        NULLIF(TRIM(shockg), '')::DOUBLE PRECISION AS shock_g,
        NULLIF(TRIM(batterylevelpct), '')::DOUBLE PRECISION AS battery_level_pct,
        NULLIF(TRIM(signalstrengthdbm), '')::DOUBLE PRECISION AS signal_strength_dbm,
        NULLIF(TRIM(storagemintempc), '')::DOUBLE PRECISION AS storage_min_temp_c,
        NULLIF(TRIM(storagemaxtempc), '')::DOUBLE PRECISION AS storage_max_temp_c,
        NULLIF(TRIM(maxhumiditypct), '')::DOUBLE PRECISION AS max_humidity_pct,
        (UPPER(TRIM(temperaturebreachflag)) = 'Y') AS src_temp_breach_flag,
        (UPPER(TRIM(humiditybreachflag)) = 'Y') AS src_humidity_breach_flag,
        NULLIF(TRIM(alertseverity), '') AS src_alert_severity,
        NULLIF(TRIM(readingquality), '') AS reading_quality,
        COALESCE(NULLIF(TRIM(datalatencyseconds), '')::DOUBLE PRECISION, 0) AS data_latency_seconds,
        (UPPER(TRIM(latearrivalflag)) = 'Y') AS late_arrival_flag,
        NULLIF(TRIM(sourcestream), '') AS source_stream
    FROM bronze.iot_streaming_data
    WHERE NULLIF(TRIM(sensorreadingid), '') IS NOT NULL
      AND NULLIF(TRIM(deviceid), '') IS NOT NULL
      AND NULLIF(TRIM(eventtimestamputc), '') IS NOT NULL
)
SELECT
    *,
    CASE
        WHEN temperature_c IS NOT NULL
         AND storage_min_temp_c IS NOT NULL
         AND storage_max_temp_c IS NOT NULL
         AND (temperature_c < storage_min_temp_c OR temperature_c > storage_max_temp_c)
        THEN TRUE
        ELSE src_temp_breach_flag
    END AS dynamic_temp_breach_flag,
    CASE
        WHEN relative_humidity_pct IS NOT NULL
         AND max_humidity_pct IS NOT NULL
         AND relative_humidity_pct > max_humidity_pct
        THEN TRUE
        ELSE src_humidity_breach_flag
    END AS dynamic_humidity_breach_flag,
    CASE
        WHEN (
            temperature_c IS NOT NULL
            AND storage_min_temp_c IS NOT NULL
            AND storage_max_temp_c IS NOT NULL
            AND (temperature_c < storage_min_temp_c OR temperature_c > storage_max_temp_c)
        )
        OR (
            relative_humidity_pct IS NOT NULL
            AND max_humidity_pct IS NOT NULL
            AND relative_humidity_pct > max_humidity_pct
        )
        OR src_temp_breach_flag
        OR src_humidity_breach_flag
        THEN TRUE
        ELSE FALSE
    END AS dynamic_excursion_flag,
    CASE
        WHEN temperature_c IS NOT NULL
         AND storage_max_temp_c IS NOT NULL
         AND (temperature_c > storage_max_temp_c + 2.0 OR temperature_c < storage_min_temp_c - 2.0)
        THEN 'Critical'
        WHEN (
            (temperature_c < storage_min_temp_c OR temperature_c > storage_max_temp_c)
            OR (relative_humidity_pct > max_humidity_pct)
            OR src_temp_breach_flag
            OR src_humidity_breach_flag
        )
        THEN 'Warning'
        ELSE COALESCE(src_alert_severity, 'Normal')
    END AS computed_alert_severity
FROM raw_iot
