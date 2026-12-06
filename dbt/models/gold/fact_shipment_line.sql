-- fact_shipment_line.sql (Transaction Fact at ShipmentID + ShipmentLineNumber grain)
{{ config(materialized='table') }}

SELECT
    (d.shipment_id || '-' || d.shipment_line_number::TEXT) AS shipment_line_pk,
    d.shipment_id,
    d.shipment_line_number,
    d.sscc18,
    d.manufacturing_order_id,
    d.production_batch_id,
    dt_disp.date_key AS dispatch_date_key,
    dt_prom.date_key AS promised_date_key,
    dt_act.date_key AS delivery_date_key,
    m.medicine_sk,
    p.plant_sk,
    w.warehouse_sk,
    c.carrier_sk,
    d.shipment_status,
    d.cold_chain_required_flag,
    d.shipped_quantity_packs,
    d.received_quantity_packs,
    d.damaged_quantity_packs,
    d.short_quantity_packs,
    d.distance_miles,
    d.transit_hours,
    (d.actual_delivery_date - d.dispatch_date) AS actual_lead_time_days,
    (d.actual_delivery_date - d.promised_delivery_date) AS delivery_delay_days,
    d.on_time_delivery_flag,
    d.in_full_delivery_flag,
    d.otif_flag,
    d.freight_cost_usd,
    d.freight_cost_per_pack_usd,
    d.temp_monitoring_required_flag,
    d.temperature_excursion_flag,
    d.proof_of_delivery_flag,
    d.delivery_exception_reason
FROM {{ ref('silver_manufacturer_deliveries') }} d
JOIN {{ ref('dim_date') }} dt_disp
  ON dt_disp.date_key = TO_CHAR(d.dispatch_date, 'YYYYMMDD')::INT
LEFT JOIN {{ ref('dim_date') }} dt_prom
  ON dt_prom.date_key = TO_CHAR(d.promised_delivery_date, 'YYYYMMDD')::INT
LEFT JOIN {{ ref('dim_date') }} dt_act
  ON dt_act.date_key = TO_CHAR(d.actual_delivery_date, 'YYYYMMDD')::INT
JOIN {{ ref('dim_medicine') }} m
  ON d.medicine_id = m.medicine_id
 AND d.dispatch_date >= m.effective_start_date
 AND d.dispatch_date < m.effective_end_date
JOIN {{ ref('dim_plant') }} p
  ON d.origin_plant_id = p.plant_id
JOIN {{ ref('dim_warehouse') }} w
  ON d.destination_warehouse_id = w.warehouse_id
JOIN {{ ref('dim_carrier') }} c
  ON d.carrier_id = c.carrier_id
 AND d.transport_mode = c.transport_mode
