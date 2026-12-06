-- silver_warehouse_inventory.sql
{{ config(materialized='view') }}

WITH ranked AS (
    SELECT
        {{ clean_null('"inventorysnapshotid"') }} AS inventory_snapshot_id,
        {{ clean_null('"snapshotdate"') }}::DATE AS snapshot_date,
        {{ clean_null('"warehouselotid"') }} AS warehouse_lot_id,
        {{ clean_null('"inboundshipmentid"') }} AS inbound_shipment_id,
        {{ clean_null('"inboundshipmentlinenumber"') }}::INT AS inbound_shipment_line_number,
        {{ clean_null('"warehouseid"') }} AS warehouse_id,
        {{ clean_null('"warehousegln"') }} AS warehouse_gln,
        {{ clean_null('"warehousename"') }} AS warehouse_name,
        {{ clean_null('"storagezoneid"') }} AS storage_zone_id,
        {{ clean_null('"storagecondition"') }} AS storage_condition,
        {{ clean_null('"productionbatchid"') }} AS production_batch_id,
        {{ clean_null('"medicineid"') }} AS medicine_id,
        {{ clean_null('"gtin14"') }} AS gtin14,
        {{ clean_null('"batchexpirydate"') }}::DATE AS batch_expiry_date,
        {{ clean_null('"daystoexpiry"') }}::INT AS days_to_expiry,
        {{ clean_null('"inventorystatus"') }} AS inventory_status,
        {{ clean_null('"openingquantitypacks"') }}::INT AS opening_quantity_packs,
        {{ clean_null('"receivedquantitypacks"') }}::INT AS received_quantity_packs,
        {{ clean_null('"putawayquantitypacks"') }}::INT AS putaway_quantity_packs,
        {{ clean_null('"quarantinequantitypacks"') }}::INT AS quarantine_quantity_packs,
        {{ clean_null('"availablequantitypacks"') }}::INT AS available_quantity_packs,
        {{ clean_null('"reservedquantitypacks"') }}::INT AS reserved_quantity_packs,
        {{ clean_null('"pickedquantitypacks"') }}::INT AS picked_quantity_packs,
        {{ clean_null('"shippedquantitypacks"') }}::INT AS shipped_quantity_packs,
        {{ clean_null('"transferinquantitypacks"') }}::INT AS transfer_in_quantity_packs,
        {{ clean_null('"transferoutquantitypacks"') }}::INT AS transfer_out_quantity_packs,
        {{ clean_null('"damagedquantitypacks"') }}::INT AS damaged_quantity_packs,
        {{ clean_null('"expiredquantitypacks"') }}::INT AS expired_quantity_packs,
        {{ clean_null('"adjustmentquantitypacks"') }}::INT AS adjustment_quantity_packs,
        {{ clean_null('"closingquantitypacks"') }}::INT AS closing_quantity_packs,
        CASE WHEN {{ clean_null('"stockoutflag"') }} = 'Y' THEN 1 ELSE 0 END AS stockout_flag,
        CASE WHEN {{ clean_null('"nearexpiryflag"') }} = 'Y' THEN 1 ELSE 0 END AS near_expiry_flag,
        CASE WHEN {{ clean_null('"fefocomplianceflag"') }} = 'Y' THEN 1 ELSE 0 END AS fefo_compliance_flag,
        CASE WHEN {{ clean_null('"cyclecountperformedflag"') }} = 'Y' THEN 1 ELSE 0 END AS cycle_count_performed_flag,
        COALESCE({{ clean_null('"cyclecountvariancepacks"') }}::INT, 0) AS cycle_count_variance_packs,
        {{ clean_null('"docktostockhours"') }}::NUMERIC(8, 2) AS dock_to_stock_hours,
        {{ clean_null('"orderpickingaccuracypct"') }}::NUMERIC(6, 2) AS order_picking_accuracy_pct,
        {{ clean_null('"allocatedbincapacitypacks"') }}::INT AS allocated_bin_capacity_packs,
        {{ clean_null('"warehousetotalcapacitypacks"') }}::INT AS warehouse_total_capacity_packs,
        {{ clean_null('"warehouseactivitystatus"') }} AS warehouse_activity_status,
        _loaded_at,
        _row_id,
        ROW_NUMBER() OVER (
            PARTITION BY {{ clean_null('"inventorysnapshotid"') }}
            ORDER BY _loaded_at DESC, _row_id DESC
        ) AS rn
    FROM bronze.warehouse_data
    WHERE {{ clean_null('"inventorysnapshotid"') }} IS NOT NULL
)
SELECT
    inventory_snapshot_id, snapshot_date, warehouse_lot_id,
    inbound_shipment_id, inbound_shipment_line_number,
    warehouse_id, warehouse_gln, warehouse_name, storage_zone_id, storage_condition,
    production_batch_id, medicine_id, gtin14, batch_expiry_date, days_to_expiry, inventory_status,
    opening_quantity_packs, received_quantity_packs, putaway_quantity_packs, quarantine_quantity_packs,
    available_quantity_packs, reserved_quantity_packs, picked_quantity_packs, shipped_quantity_packs,
    transfer_in_quantity_packs, transfer_out_quantity_packs, damaged_quantity_packs,
    expired_quantity_packs, adjustment_quantity_packs, closing_quantity_packs,
    stockout_flag, near_expiry_flag, fefo_compliance_flag,
    cycle_count_performed_flag, cycle_count_variance_packs,
    dock_to_stock_hours, order_picking_accuracy_pct,
    allocated_bin_capacity_packs, warehouse_total_capacity_packs, warehouse_activity_status,
    _loaded_at, _row_id
FROM ranked
WHERE rn = 1
