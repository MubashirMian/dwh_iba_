-- silver_manufacturing_batches.sql
{{ config(materialized='view') }}

WITH ranked AS (
    SELECT
        {{ clean_null('"manufacturingorderid"') }} AS manufacturing_order_id,
        {{ clean_null('"productionbatchid"') }} AS production_batch_id,
        {{ clean_null('"medicineid"') }} AS medicine_id,
        {{ clean_null('"gtin14"') }} AS gtin14,
        {{ clean_null('"plantid"') }} AS plant_id,
        {{ clean_null('"orderdate"') }}::DATE AS order_date,
        {{ clean_null('"demandsignalsource"') }} AS demand_signal_source,
        {{ clean_null('"planningruntype"') }} AS planning_run_type,
        {{ clean_null('"manufacturingpriority"') }} AS manufacturing_priority,
        {{ clean_null('"plannedstartdate"') }}::DATE AS planned_start_date,
        {{ clean_null('"plannedcompletiondate"') }}::DATE AS planned_completion_date,
        {{ clean_null('"actualstartdate"') }}::DATE AS actual_start_date,
        {{ clean_null('"actualcompletiondate"') }}::DATE AS actual_completion_date,
        {{ clean_null('"plannedquantitypacks"') }}::INT AS planned_quantity_packs,
        {{ clean_null('"actualquantitypacks"') }}::INT AS actual_quantity_packs,
        {{ clean_null('"rejectedquantitypacks"') }}::INT AS rejected_quantity_packs,
        {{ clean_null('"releasedquantitypacks"') }}::INT AS released_quantity_packs,
        {{ clean_null('"yieldpct"') }}::NUMERIC(6, 2) AS yield_pct,
        {{ clean_null('"batchstatus"') }} AS batch_status,
        {{ clean_null('"qualityteststatus"') }} AS quality_test_status,
        {{ clean_null('"qualitysampledate"') }}::DATE AS quality_sample_date,
        {{ clean_null('"batchreleasedate"') }}::DATE AS batch_release_date,
        {{ clean_null('"expirydate"') }}::DATE AS expiry_date,
        {{ clean_null('"standardbatchsizepacks"') }}::INT AS standard_batch_size_packs,
        {{ clean_null('"manufacturingleadtimedays"') }}::INT AS manufacturing_lead_time_days,
        {{ clean_null('"setuphours"') }}::NUMERIC(8, 2) AS setup_hours,
        {{ clean_null('"runhours"') }}::NUMERIC(8, 2) AS run_hours,
        {{ clean_null('"downtimehours"') }}::NUMERIC(8, 2) AS downtime_hours,
        {{ clean_null('"delaydays"') }}::INT AS delay_days,
        {{ clean_null('"delayreason"') }} AS delay_reason,
        {{ clean_null('"laborcostusd"') }}::NUMERIC(12, 2) AS labor_cost_usd,
        {{ clean_null('"materialcostusd"') }}::NUMERIC(12, 2) AS material_cost_usd,
        {{ clean_null('"overheadcostusd"') }}::NUMERIC(12, 2) AS overhead_cost_usd,
        {{ clean_null('"totalmanufacturingcostusd"') }}::NUMERIC(12, 2) AS total_manufacturing_cost_usd,
        {{ clean_null('"costperreleasedpackusd"') }}::NUMERIC(10, 4) AS cost_per_released_pack_usd,
        CASE WHEN {{ clean_null('"deviationflag"') }} = 'Y' THEN 1 ELSE 0 END AS deviation_flag,
        {{ clean_null('"deviationcategory"') }} AS deviation_category,
        {{ clean_null('"sourcesystem"') }} AS source_system,
        _loaded_at,
        _row_id,
        ROW_NUMBER() OVER (
            PARTITION BY {{ clean_null('"productionbatchid"') }}
            ORDER BY _loaded_at DESC, _row_id DESC
        ) AS rn
    FROM bronze.manufacturing_data
    WHERE {{ clean_null('"productionbatchid"') }} IS NOT NULL
      AND {{ clean_null('"medicineid"') }} IS NOT NULL
)
SELECT
    manufacturing_order_id, production_batch_id, medicine_id, gtin14, plant_id,
    order_date, demand_signal_source, planning_run_type, manufacturing_priority,
    planned_start_date, planned_completion_date, actual_start_date, actual_completion_date,
    planned_quantity_packs, actual_quantity_packs, rejected_quantity_packs, released_quantity_packs,
    yield_pct, batch_status, quality_test_status, quality_sample_date, batch_release_date,
    expiry_date, standard_batch_size_packs, manufacturing_lead_time_days,
    setup_hours, run_hours, downtime_hours, delay_days, delay_reason,
    labor_cost_usd, material_cost_usd, overhead_cost_usd, total_manufacturing_cost_usd,
    cost_per_released_pack_usd, deviation_flag, deviation_category, source_system,
    _loaded_at, _row_id
FROM ranked
WHERE rn = 1
