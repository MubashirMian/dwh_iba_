-- fact_manufacturing_batch.sql (Accumulating Snapshot at ProductionBatchID grain)
{{ config(materialized='table') }}

SELECT
    b.production_batch_id,
    b.manufacturing_order_id,
    d_ord.date_key AS order_date_key,
    d_rel.date_key AS release_date_key,
    d_exp.date_key AS expiry_date_key,
    m.medicine_sk,
    p.plant_sk,
    b.demand_signal_source,
    b.planning_run_type,
    b.manufacturing_priority,
    b.batch_status,
    b.quality_test_status,
    b.planned_start_date,
    b.planned_completion_date,
    b.actual_start_date,
    b.actual_completion_date,
    b.batch_release_date,
    b.expiry_date,
    b.planned_quantity_packs,
    b.actual_quantity_packs,
    b.rejected_quantity_packs,
    b.released_quantity_packs,
    b.yield_pct,
    b.manufacturing_lead_time_days,
    b.setup_hours,
    b.run_hours,
    b.downtime_hours,
    b.delay_days,
    b.delay_reason,
    b.labor_cost_usd,
    b.material_cost_usd,
    b.overhead_cost_usd,
    b.total_manufacturing_cost_usd,
    b.cost_per_released_pack_usd,
    b.deviation_flag,
    b.deviation_category
FROM {{ ref('silver_manufacturing_batches') }} b
JOIN {{ ref('dim_date') }} d_ord
  ON d_ord.date_key = TO_CHAR(b.order_date, 'YYYYMMDD')::INT
LEFT JOIN {{ ref('dim_date') }} d_rel
  ON d_rel.date_key = TO_CHAR(b.batch_release_date, 'YYYYMMDD')::INT
LEFT JOIN {{ ref('dim_date') }} d_exp
  ON d_exp.date_key = TO_CHAR(b.expiry_date, 'YYYYMMDD')::INT
JOIN {{ ref('dim_medicine') }} m
  ON b.medicine_id = m.medicine_id
 AND b.order_date >= m.effective_start_date
 AND b.order_date < m.effective_end_date
JOIN {{ ref('dim_plant') }} p
  ON b.plant_id = p.plant_id
