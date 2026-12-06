-- silver_manufacturer_deliveries.sql
{{ config(materialized='view') }}

WITH ranked AS (
    SELECT
        {{ clean_null('"shipmentid"') }} AS shipment_id,
        {{ clean_null('"shipmentlinenumber"') }}::INT AS shipment_line_number,
        {{ clean_null('"sscc18"') }} AS sscc18,
        {{ clean_null('"manufacturingorderid"') }} AS manufacturing_order_id,
        {{ clean_null('"productionbatchid"') }} AS production_batch_id,
        {{ clean_null('"medicineid"') }} AS medicine_id,
        {{ clean_null('"gtin14"') }} AS gtin14,
        {{ clean_null('"originplantid"') }} AS origin_plant_id,
        {{ clean_null('"originplantgln"') }} AS origin_plant_gln,
        {{ clean_null('"originplantname"') }} AS origin_plant_name,
        {{ clean_null('"destinationwarehouseid"') }} AS destination_warehouse_id,
        {{ clean_null('"destinationwarehousegln"') }} AS destination_warehouse_gln,
        {{ clean_null('"destinationwarehousename"') }} AS destination_warehouse_name,
        {{ clean_null('"destinationcity"') }} AS destination_city,
        {{ clean_null('"destinationstate"') }} AS destination_state,
        {{ clean_null('"destinationcountrycode"') }} AS destination_country_code,
        {{ clean_null('"carrierid"') }} AS carrier_id,
        {{ clean_null('"carriername"') }} AS carrier_name,
        {{ clean_null('"transportmode"') }} AS transport_mode,
        CASE WHEN {{ clean_null('"coldchainrequiredflag"') }} = 'Y' THEN 1 ELSE 0 END AS cold_chain_required_flag,
        {{ clean_null('"dispatchdate"') }}::DATE AS dispatch_date,
        {{ clean_null('"promiseddeliverydate"') }}::DATE AS promised_delivery_date,
        {{ clean_null('"actualdeliverydate"') }}::DATE AS actual_delivery_date,
        {{ clean_null('"shipmentstatus"') }} AS shipment_status,
        {{ clean_null('"shippedquantitypacks"') }}::INT AS shipped_quantity_packs,
        {{ clean_null('"receivedquantitypacks"') }}::INT AS received_quantity_packs,
        {{ clean_null('"damagedquantitypacks"') }}::INT AS damaged_quantity_packs,
        {{ clean_null('"shortquantitypacks"') }}::INT AS short_quantity_packs,
        {{ clean_null('"distancemiles"') }}::NUMERIC(10, 2) AS distance_miles,
        {{ clean_null('"transithours"') }}::NUMERIC(10, 2) AS transit_hours,
        CASE WHEN {{ clean_null('"ontimedeliveryflag"') }} = 'Y' THEN 1 ELSE 0 END AS on_time_delivery_flag,
        CASE WHEN {{ clean_null('"infulldeliveryflag"') }} = 'Y' THEN 1 ELSE 0 END AS in_full_delivery_flag,
        CASE WHEN {{ clean_null('"otifflag"') }} = 'Y' THEN 1 ELSE 0 END AS otif_flag,
        {{ clean_null('"freightcostusd"') }}::NUMERIC(12, 2) AS freight_cost_usd,
        {{ clean_null('"freightcostperpackusd"') }}::NUMERIC(10, 4) AS freight_cost_per_pack_usd,
        {{ clean_null('"sealnumber"') }} AS seal_number,
        CASE WHEN {{ clean_null('"temperaturemonitoringrequiredflag"') }} = 'Y' THEN 1 ELSE 0 END AS temp_monitoring_required_flag,
        CASE WHEN {{ clean_null('"temperatureexcursionflag"') }} = 'Y' THEN 1 ELSE 0 END AS temperature_excursion_flag,
        CASE WHEN {{ clean_null('"proofofdeliveryflag"') }} = 'Y' THEN 1 ELSE 0 END AS proof_of_delivery_flag,
        {{ clean_null('"deliveryexceptionreason"') }} AS delivery_exception_reason,
        {{ clean_null('"sourcesystem"') }} AS source_system,
        _loaded_at,
        _row_id,
        ROW_NUMBER() OVER (
            PARTITION BY {{ clean_null('"shipmentid"') }}, {{ clean_null('"shipmentlinenumber"') }}
            ORDER BY _loaded_at DESC, _row_id DESC
        ) AS rn
    FROM bronze.manufacturer_delivery_data
    WHERE {{ clean_null('"shipmentid"') }} IS NOT NULL
      AND {{ clean_null('"shipmentlinenumber"') }} IS NOT NULL
)
SELECT
    shipment_id, shipment_line_number, sscc18, manufacturing_order_id, production_batch_id,
    medicine_id, gtin14, origin_plant_id, origin_plant_gln, origin_plant_name,
    destination_warehouse_id, destination_warehouse_gln, destination_warehouse_name,
    destination_city, destination_state, destination_country_code,
    carrier_id, carrier_name, transport_mode, cold_chain_required_flag,
    dispatch_date, promised_delivery_date, actual_delivery_date, shipment_status,
    shipped_quantity_packs, received_quantity_packs, damaged_quantity_packs, short_quantity_packs,
    distance_miles, transit_hours, on_time_delivery_flag, in_full_delivery_flag, otif_flag,
    freight_cost_usd, freight_cost_per_pack_usd, seal_number,
    temp_monitoring_required_flag, temperature_excursion_flag, proof_of_delivery_flag,
    delivery_exception_reason, source_system, _loaded_at, _row_id
FROM ranked
WHERE rn = 1
