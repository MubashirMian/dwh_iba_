-- dim_medicine.sql (SCD Type 2 conformed across SDI + IRM)
{{ config(materialized='table') }}

WITH deduped AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY medicine_id, effective_from_date
            ORDER BY _loaded_at DESC, _row_id DESC
        ) AS version_rn
    FROM {{ ref('silver_master_data') }}
),
ordered AS (
    SELECT
        *,
        LEAD(effective_from_date) OVER (
            PARTITION BY medicine_id
            ORDER BY effective_from_date ASC
        ) AS next_effective_date
    FROM deduped
    WHERE version_rn = 1
)
SELECT
    ROW_NUMBER() OVER (ORDER BY medicine_id, effective_from_date) AS medicine_sk,
    medicine_id,
    internal_sku,
    gtin14,
    generic_name,
    brand_name,
    disease_category,
    icd10_category,
    atc_code,
    therapeutic_class,
    dosage_form,
    strength,
    wholesale_price_usd,
    recommended_retail_price_usd,
    unit_manufacturing_cost_usd,
    storage_min_temp_c,
    storage_max_temp_c,
    CASE
        WHEN storage_min_temp_c <= 2 THEN '2°C to 8°C (Cold-Chain)'
        ELSE '15°C to 25°C (Controlled Room)'
    END AS storage_band,
    CASE WHEN cold_chain_flag = 'Y' THEN TRUE ELSE FALSE END AS cold_chain_flag,
    shelf_life_months,
    min_remaining_shelf_life_days,
    safety_stock_days,
    reorder_review_cycle_days,
    manufacturing_lead_time_days,
    standard_batch_size_packs,
    primary_supplier_id,
    primary_plant_id,
    effective_from_date AS effective_start_date,
    COALESCE(next_effective_date, DATE '9999-12-31') AS effective_end_date,
    CASE WHEN next_effective_date IS NULL THEN TRUE ELSE FALSE END AS is_current_flag
FROM ordered
