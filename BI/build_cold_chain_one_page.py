#!/usr/bin/env python3
"""
BI/build_cold_chain_one_page.py
Builds Phase 3: End-to-End Traceability & Cold Chain Performance Data Mart Power BI Project:
  - BI/ColdChain.pbip
  - BI/ColdChain.SemanticModel (TMDL)
  - BI/ColdChain.Report (PBIR, single 16:9 1280x720 executive page, 11 visuals, zero scrolling)
"""
import os
import json
import shutil

BI_DIR = r"C:\Users\dell\Pictures\datawarehouse dashboard\BI"
IRM_SM = os.path.join(BI_DIR, "IRM.SemanticModel")
IRM_RP = os.path.join(BI_DIR, "IRM.Report")
CC_SM = os.path.join(BI_DIR, "ColdChain.SemanticModel")
CC_RP = os.path.join(BI_DIR, "ColdChain.Report")

VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

# 1. Write ColdChain.pbip
with open(os.path.join(BI_DIR, "ColdChain.pbip"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "ColdChain.Report"}}],
        "settings": {"enableAutoRecovery": True}
    }, f, indent=2)

# 2. Clone IRM.SemanticModel -> ColdChain.SemanticModel and add Cold-Chain tables/measures
if os.path.exists(CC_SM):
    shutil.rmtree(CC_SM)
shutil.copytree(IRM_SM, CC_SM)

tables_dir = os.path.join(CC_SM, "definition", "tables")

def make_pg_partition(schema_name, table_name):
    return f"""\tpartition {table_name} = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5432", "dwh"),
\t\t\t\t    {schema_name}_{table_name} = Source{{[Schema="{schema_name}",Item="{table_name}"]}}[Data]
\t\t\t\tin
\t\t\t\t    {schema_name}_{table_name}
"""

with open(os.path.join(tables_dir, "dim_device.tmdl"), "w", encoding="utf-8") as f:
    f.write("""table dim_device
\tlineageTag: cc-tbl-dim-device

\tcolumn device_sk
\t\tdataType: int64
\t\tisKey
\t\tlineageTag: cc-col-device-sk
\t\tsummarizeBy: none
\t\tsourceColumn: device_sk

\tcolumn device_id
\t\tdataType: string
\t\tlineageTag: cc-col-device-id
\t\tsummarizeBy: none
\t\tsourceColumn: device_id

\tcolumn device_type
\t\tdataType: string
\t\tlineageTag: cc-col-device-type
\t\tsummarizeBy: none
\t\tsourceColumn: device_type

\tcolumn asset_type
\t\tdataType: string
\t\tlineageTag: cc-col-asset-type
\t\tsummarizeBy: none
\t\tsourceColumn: asset_type

\tcolumn storage_zone_id
\t\tdataType: string
\t\tlineageTag: cc-col-zone-id
\t\tsummarizeBy: none
\t\tsourceColumn: storage_zone_id

\tcolumn warehouse_id
\t\tdataType: string
\t\tlineageTag: cc-col-dev-wh-id
\t\tsummarizeBy: none
\t\tsourceColumn: warehouse_id

""" + make_pg_partition("gold", "dim_device"))

with open(os.path.join(tables_dir, "dim_vehicle.tmdl"), "w", encoding="utf-8") as f:
    f.write("""table dim_vehicle
\tlineageTag: cc-tbl-dim-vehicle

\tcolumn vehicle_sk
\t\tdataType: int64
\t\tisKey
\t\tlineageTag: cc-col-vehicle-sk
\t\tsummarizeBy: none
\t\tsourceColumn: vehicle_sk

\tcolumn device_id
\t\tdataType: string
\t\tlineageTag: cc-col-veh-device-id
\t\tsummarizeBy: none
\t\tsourceColumn: device_id

\tcolumn shipment_id
\t\tdataType: string
\t\tlineageTag: cc-col-veh-ship-id
\t\tsummarizeBy: none
\t\tsourceColumn: shipment_id

\tcolumn carrier_name
\t\tdataType: string
\t\tlineageTag: cc-col-veh-carrier
\t\tsummarizeBy: none
\t\tsourceColumn: carrier_name

\tcolumn transport_mode
\t\tdataType: string
\t\tlineageTag: cc-col-veh-mode
\t\tsummarizeBy: none
\t\tsourceColumn: transport_mode

""" + make_pg_partition("gold", "dim_vehicle"))

with open(os.path.join(tables_dir, "fact_iot_telemetry_hourly.tmdl"), "w", encoding="utf-8") as f:
    f.write("""table fact_iot_telemetry_hourly
\tlineageTag: cc-tbl-fact-iot

\tcolumn telemetry_hour_pk
\t\tdataType: string
\t\tisKey
\t\tlineageTag: cc-col-iot-pk
\t\tsummarizeBy: none
\t\tsourceColumn: telemetry_hour_pk

\tcolumn event_hour
\t\tdataType: dateTime
\t\tlineageTag: cc-col-event-hour
\t\tsummarizeBy: none
\t\tsourceColumn: event_hour

\tcolumn date_key
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-date-key
\t\tsummarizeBy: none
\t\tsourceColumn: date_key

\tcolumn device_sk
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-device-sk
\t\tsummarizeBy: none
\t\tsourceColumn: device_sk

\tcolumn warehouse_sk
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-wh-sk
\t\tsummarizeBy: none
\t\tsourceColumn: warehouse_sk

\tcolumn vehicle_sk
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-veh-sk
\t\tsummarizeBy: none
\t\tsourceColumn: vehicle_sk

\tcolumn carrier_sk
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-car-sk
\t\tsummarizeBy: none
\t\tsourceColumn: carrier_sk

\tcolumn asset_type
\t\tdataType: string
\t\tlineageTag: cc-col-iot-asset
\t\tsummarizeBy: none
\t\tsourceColumn: asset_type

\tcolumn storage_zone_id
\t\tdataType: string
\t\tlineageTag: cc-col-iot-zone
\t\tsummarizeBy: none
\t\tsourceColumn: storage_zone_id

\tcolumn reading_count
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-reads
\t\tsummarizeBy: sum
\t\tsourceColumn: reading_count

\tcolumn avg_temp_c
\t\tdataType: double
\t\tlineageTag: cc-col-iot-avgtemp
\t\tsummarizeBy: average
\t\tsourceColumn: avg_temp_c

\tcolumn max_temp_c
\t\tdataType: double
\t\tlineageTag: cc-col-iot-maxtemp
\t\tsummarizeBy: max
\t\tsourceColumn: max_temp_c

\tcolumn temp_breach_count
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-tbreach
\t\tsummarizeBy: sum
\t\tsourceColumn: temp_breach_count

\tcolumn humidity_breach_count
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-hbreach
\t\tsummarizeBy: sum
\t\tsourceColumn: humidity_breach_count

\tcolumn excursion_count
\t\tdataType: int64
\t\tlineageTag: cc-col-iot-exc
\t\tsummarizeBy: sum
\t\tsourceColumn: excursion_count

\tcolumn avg_latency_seconds
\t\tdataType: double
\t\tlineageTag: cc-col-iot-lat
\t\tsummarizeBy: average
\t\tsourceColumn: avg_latency_seconds

""" + make_pg_partition("gold", "fact_iot_telemetry_hourly"))

# Append Cold-Chain relationships
with open(os.path.join(CC_SM, "definition", "relationships.tmdl"), "a", encoding="utf-8") as f:
    f.write("""
relationship cc-rel-iot-date
\tfromColumn: fact_iot_telemetry_hourly.date_key
\ttoColumn: dim_date.date_key

relationship cc-rel-iot-device
\tfromColumn: fact_iot_telemetry_hourly.device_sk
\ttoColumn: dim_device.device_sk

relationship cc-rel-iot-wh
\tfromColumn: fact_iot_telemetry_hourly.warehouse_sk
\ttoColumn: dim_warehouse.warehouse_sk

relationship cc-rel-iot-veh
\tfromColumn: fact_iot_telemetry_hourly.vehicle_sk
\ttoColumn: dim_vehicle.vehicle_sk

relationship cc-rel-iot-car
\tfromColumn: fact_iot_telemetry_hourly.carrier_sk
\ttoColumn: dim_carrier.carrier_sk
""")

# Register new tables in model.tmdl
with open(os.path.join(CC_SM, "definition", "model.tmdl"), "a", encoding="utf-8") as f:
    f.write("\nref table dim_device\nref table dim_vehicle\nref table fact_iot_telemetry_hourly\n")

# Append Cold-Chain measures to _Measures.tmdl
with open(os.path.join(tables_dir, "_Measures.tmdl"), "a", encoding="utf-8") as f:
    f.write("""
\tmeasure CC_TotalExcursions = SUM(fact_iot_telemetry_hourly[excursion_count])
\t\tformatString: #,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-total-exc

\tmeasure CC_TempBreaches = SUM(fact_iot_telemetry_hourly[temp_breach_count])
\t\tformatString: #,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-temp-breach

\tmeasure CC_HumidityBreaches = SUM(fact_iot_telemetry_hourly[humidity_breach_count])
\t\tformatString: #,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-hum-breach

\tmeasure CC_AvgLatencySec = AVERAGE(fact_iot_telemetry_hourly[avg_latency_seconds])
\t\tformatString: 0.0"s"
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-avg-lat

\tmeasure CC_OTIF_Pct = DIVIDE(SUM(fact_shipment_line[otif_flag]), COUNTROWS(fact_shipment_line), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-otif-pct

\tmeasure CC_FreightPerPack_USD = DIVIDE(SUM(fact_shipment_line[freight_cost_usd]), SUM(fact_shipment_line[shipped_quantity_packs]), 0)
\t\tformatString: $#,##0.000
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-freight-pack

\tmeasure CC_TotalFreight_USD = SUM(fact_shipment_line[freight_cost_usd])
\t\tformatString: $#,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-total-freight

\tmeasure CC_Headline_Text = "Cold Chain: " & FORMAT([CC_TotalExcursions], "#,##0") & " excursions (" & FORMAT([CC_TempBreaches], "#,##0") & " temp, " & FORMAT([CC_HumidityBreaches], "#,##0") & " humidity) | Carrier OTIF " & FORMAT([CC_OTIF_Pct], "0.0%")
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-headline

\tmeasure CC_Target_OTIF = 0.95
\t\tformatString: 0.0%
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-tgt-otif

\tmeasure CC_Target_FreightPerPack = 0.30
\t\tformatString: $#,##0.000
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-tgt-freight

\tmeasure CC_TempBreach_Perf = IF([CC_TempBreaches] = 0, "▲ On Target (0)", "▼ Alert: " & FORMAT([CC_TempBreaches], "#,##0") & " | Target: 0")
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-perf-temp

\tmeasure CC_HumBreach_Perf = IF([CC_HumidityBreaches] = 0, "▲ On Target (0)", "▼ Alert: " & FORMAT([CC_HumidityBreaches], "#,##0") & " | Target: 0")
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-perf-hum

\tmeasure CC_OTIF_Perf =
\t\t\tVAR _d = [CC_OTIF_Pct] - [CC_Target_OTIF]
\t\t\tRETURN IF(_d >= 0, "▲ +" & FORMAT(_d, "0.0%") & " vs 95% Target", "▼ " & FORMAT(_d, "0.0%") & " vs 95% Target")
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-perf-otif

\tmeasure CC_Freight_Perf =
\t\t\tVAR _d = [CC_FreightPerPack_USD] - [CC_Target_FreightPerPack]
\t\t\tRETURN IF(_d <= 0, "▲ " & FORMAT(-_d, "$#,##0.000") & " under $0.30 Target", "▼ +" & FORMAT(_d, "$#,##0.000") & " over $0.30 Target")
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-perf-freight

\tmeasure CC_LastRefresh_Text = "Latest Telemetry: " & FORMAT(MAX(fact_iot_telemetry_hourly[event_hour]), "dd/MM/yy HH:mm") & " UTC"
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-last-refresh

\tmeasure CC_Hotspot_TempBreaches = IF([CC_TotalExcursions] > 0, [CC_TempBreaches], BLANK())
\t\tformatString: #,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-hs-temp

\tmeasure CC_Hotspot_HumBreaches = IF([CC_TotalExcursions] > 0, [CC_HumidityBreaches], BLANK())
\t\tformatString: #,##0
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-hs-hum

\tmeasure CC_Hotspot_Latency = IF([CC_TotalExcursions] > 0, [CC_AvgLatencySec], BLANK())
\t\tformatString: 0.0"s"
\t\tdisplayFolder: 06_ColdChain
\t\tlineageTag: cc-m-hs-lat
""")

# 3. Build ColdChain.Report (Single 16:9 1280x720 page)
if os.path.exists(CC_RP):
    shutil.rmtree(CC_RP)
os.makedirs(CC_RP, exist_ok=True)

with open(os.path.join(CC_RP, ".platform"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": "ColdChain"},
        "config": {"version": "2.0", "logicalId": "a1b2c3d4-e5f6-4789-abcd-1234567890ef"}
    }, f, indent=2)

with open(os.path.join(CC_RP, "definition.pbir"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../ColdChain.SemanticModel"}}
    }, f, indent=2)

reg_dir = os.path.join(CC_RP, "StaticResources", "RegisteredResources")
shared_dir = os.path.join(CC_RP, "StaticResources", "SharedResources", "BaseThemes")
os.makedirs(reg_dir, exist_ok=True)
os.makedirs(shared_dir, exist_ok=True)
with open(os.path.join(IRM_RP, "StaticResources", "RegisteredResources", "SDIProfessional.json"), "r", encoding="utf-8") as f:
    theme_txt = f.read()
theme_txt = (theme_txt
    .replace("#1B3A5C", "#5B21B6")
    .replace("#8FA9C4", "#EC4899")
    .replace("#C0392B", "#DC2626")
    .replace("#2E8B6E", "#059669")
    .replace("#F3F5F8", "#FAF5FF"))
with open(os.path.join(reg_dir, "SDIProfessional.json"), "w", encoding="utf-8") as f:
    f.write(theme_txt)
shutil.copy2(os.path.join(IRM_RP, "StaticResources", "SharedResources", "BaseThemes", "CY26SU02.json"),
             os.path.join(shared_dir, "CY26SU02.json"))

def_dir = os.path.join(CC_RP, "definition")
pages_dir = os.path.join(def_dir, "pages")
page_name = "page_01_cold_chain_executive"
p_dir = os.path.join(pages_dir, page_name)
v_dir = os.path.join(p_dir, "visuals")
os.makedirs(v_dir, exist_ok=True)

shutil.copy2(os.path.join(IRM_RP, "definition", "report.json"), os.path.join(def_dir, "report.json"))
shutil.copy2(os.path.join(IRM_RP, "definition", "version.json"), os.path.join(def_dir, "version.json"))

with open(os.path.join(pages_dir, "pages.json"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [page_name],
        "activePageName": page_name
    }, f, indent=2)

with open(os.path.join(p_dir, "page.json"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": PAGE_SCHEMA,
        "name": page_name,
        "displayName": "Cold Chain & Delivery Performance",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{
                "properties": {
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FAF5FF'"}}}}},
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}}
                }
            }]
        }
    }, f, indent=2)

def lit(v):
    return {"expr": {"Literal": {"Value": v}}}

def solid(hex_color):
    return {"solid": {"color": lit(f"'{hex_color}'")}}

def col_field(tbl, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tbl}}, "Property": col}}

def meas_field(m):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": m}}

def write_vis(name, cfg):
    d = os.path.join(v_dir, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "visual.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

# HEADER: Banner (w=664) + Last Refreshed (w=188) + Asset Type (w=188) + Region (w=188) -> exact 1248px width with 12px gutters
write_vis("headline", {
    "$schema": VC_SCHEMA,
    "name": "headline",
    "position": {"x": 16, "y": 12, "z": 1000, "height": 64, "width": 664, "tabOrder": 1000},
    "visual": {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [{"field": meas_field("CC_Headline_Text"), "queryRef": "_Measures.CC_Headline_Text"}]}}},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'COLD CHAIN & DELIVERY PERFORMANCE'"), "fontColor": solid("#FBCFE8"), "fontSize": lit("10D"), "bold": lit("true")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#5B21B6"), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": solid("#5B21B6"), "radius": lit("8D")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "general": [{"properties": {"altText": lit("'Executive summary of thermal excursions and carrier OTIF.'")}}]
        },
        "objects": {
            "labels": [{"properties": {"color": solid("#FFFFFF"), "fontSize": lit("11D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}]
        }
    }
})

write_vis("last_refresh", {
    "$schema": VC_SCHEMA,
    "name": "last_refresh",
    "position": {"x": 692, "y": 12, "z": 1050, "height": 64, "width": 172, "tabOrder": 1050},
    "visual": {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [{"field": meas_field("CC_LastRefresh_Text"), "queryRef": "_Measures.CC_LastRefresh_Text"}]}}},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'DATA STATUS'"), "fontColor": solid("#5B21B6"), "fontSize": lit("9D"), "bold": lit("true")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#FFFFFF"), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": solid("#E9D5FF"), "radius": lit("8D")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "general": [{"properties": {"altText": lit("'Latest telemetry refresh timestamp.'")}}]
        },
        "objects": {
            "labels": [{"properties": {"color": solid("#1F2933"), "fontSize": lit("9D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}]
        }
    }
})

def make_slicer(name, x, w, z, tbl, col, title, alt):
    write_vis(name, {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": 12, "z": z, "height": 64, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [{"field": col_field(tbl, col), "queryRef": f"{tbl}.{col}", "active": True}]}}},
            "objects": {
                "data": [{"properties": {"mode": lit("'Dropdown'")}}],
                "header": [{"properties": {"show": lit("false")}}],
                "items": [{"properties": {"fontColor": solid("#1F2933"), "textSize": lit("10D")}}],
                "selection": [{"properties": {"selectAllCheckboxEnabled": lit("true"), "singleSelect": lit("false")}}]
            },
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontSize": lit("10D"), "fontColor": solid("#5B21B6")}}],
                "general": [{"properties": {"altText": lit(f"'{alt}'")}}]
            }
        }
    })

make_slicer("sl_asset_type", 876, 188, 1100, "fact_iot_telemetry_hourly", "asset_type", "Asset Type", "Filter by WarehouseZone or Shipment")
make_slicer("sl_region", 1076, 188, 1200, "dim_warehouse", "region", "Region", "Filter by Region")

# TIER 1: 4 KPIs (y=88, h=70) + Performance Indicator Strip (y=158, h=34)
def make_kpi(name, x, z, measure, perf_measure, title, alt, accent_color):
    write_vis(name, {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": 88, "z": z, "height": 70, "width": 303, "tabOrder": z},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [{"field": meas_field(measure), "queryRef": f"_Measures.{measure}"}]}}},
            "objects": {
                "labels": [{"properties": {"color": solid(accent_color), "fontSize": lit("24D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
                "categoryLabels": [{"properties": {"show": lit("false")}}]
            },
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": solid("#4C1D95"), "fontSize": lit("10D"), "bold": lit("true")}}],
                "border": [{"properties": {"show": lit("true"), "color": solid("#E9D5FF"), "radius": lit("6D")}}],
                "general": [{"properties": {"altText": lit(f"'{alt}'")}}]
            }
        }
    })
    write_vis(f"{name}_perf", {
        "$schema": VC_SCHEMA,
        "name": f"{name}_perf",
        "position": {"x": x, "y": 158, "z": z + 10, "height": 34, "width": 303, "tabOrder": z + 10},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [{"field": meas_field(perf_measure), "queryRef": f"_Measures.{perf_measure}"}]}}},
            "objects": {
                "labels": [{"properties": {"color": solid(accent_color), "fontSize": lit("10D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
                "categoryLabels": [{"properties": {"show": lit("false")}}]
            },
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("false")}}],
                "background": [{"properties": {"show": lit("true"), "color": solid("#F5F3FF"), "transparency": lit("0D")}}],
                "border": [{"properties": {"show": lit("true"), "color": solid("#E9D5FF"), "radius": lit("6D")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
                "general": [{"properties": {"altText": lit(f"'{alt} performance indicator'")}}]
            }
        }
    })

make_kpi("kpi_temp_breach", 16, 1300, "CC_TempBreaches", "CC_TempBreach_Perf", "Temperature Breaches", "Total temperature excursion readings", "#DC2626")
make_kpi("kpi_hum_breach", 331, 1400, "CC_HumidityBreaches", "CC_HumBreach_Perf", "Humidity Breaches", "Total humidity excursion readings", "#DC2626")
make_kpi("kpi_otif", 646, 1500, "CC_OTIF_Pct", "CC_OTIF_Perf", "Carrier OTIF %", "On-Time In-Full delivery rate vs 95% target", "#DC2626")
make_kpi("kpi_freight", 961, 1600, "CC_FreightPerPack_USD", "CC_Freight_Perf", "Freight Cost / Pack", "Freight cost per shipped pack USD vs $0.30 target", "#059669")

# TIER 2: Excursions by Warehouse & Carrier OTIF % (y=204, h=224, exact 618+618 alignment)
write_vis("c_wh_excursions", {
    "$schema": VC_SCHEMA,
    "name": "c_wh_excursions",
    "position": {"x": 16, "y": 204, "z": 1700, "height": 224, "width": 618, "tabOrder": 1700},
    "visual": {
        "visualType": "barChart",
        "query": {"queryState": {
            "Category": {"projections": [{"field": col_field("dim_warehouse", "warehouse_name"), "queryRef": "dim_warehouse.warehouse_name", "active": True}]},
            "Y": {"projections": [
                {"field": meas_field("CC_TempBreaches"), "queryRef": "_Measures.CC_TempBreaches", "displayName": "Temp Breaches"},
                {"field": meas_field("CC_HumidityBreaches"), "queryRef": "_Measures.CC_HumidityBreaches", "displayName": "Humidity Breaches"}
            ]}
        }},
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Excursions by Warehouse (Purple: Temp | Pink: Humidity)'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Stacked bar chart of thermal and humidity excursions by warehouse.'")}}]
        }
    }
})

write_vis("c_carrier_otif", {
    "$schema": VC_SCHEMA,
    "name": "c_carrier_otif",
    "position": {"x": 646, "y": 204, "z": 1800, "height": 224, "width": 618, "tabOrder": 1800},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [{"field": col_field("dim_carrier", "carrier_name"), "queryRef": "dim_carrier.carrier_name", "active": True}]},
                "Y": {"projections": [{"field": meas_field("CC_OTIF_Pct"), "queryRef": "_Measures.CC_OTIF_Pct", "displayName": "OTIF %"}]}
            },
            "sortDefinition": {"sort": [{"field": meas_field("CC_OTIF_Pct"), "direction": "Descending"}], "isDefaultSort": True}
        },
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Carrier On-Time In-Full (OTIF %) Performance'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Carrier ranking by OTIF percentage.'")}}]
        }
    }
})

# TIER 3: Equal 618+618 alignment matching Tier 2 center gutter
write_vis("t_zone_excursions", {
    "$schema": VC_SCHEMA,
    "name": "t_zone_excursions",
    "position": {"x": 16, "y": 440, "z": 1900, "height": 268, "width": 618, "tabOrder": 1900},
    "visual": {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": [
                {"field": col_field("dim_device", "device_id"), "queryRef": "dim_device.device_id", "displayName": "Device"},
                {"field": col_field("fact_iot_telemetry_hourly", "storage_zone_id"), "queryRef": "fact_iot_telemetry_hourly.storage_zone_id", "displayName": "Zone"},
                {"field": meas_field("CC_Hotspot_TempBreaches"), "queryRef": "_Measures.CC_Hotspot_TempBreaches", "displayName": "Temp"},
                {"field": meas_field("CC_Hotspot_HumBreaches"), "queryRef": "_Measures.CC_Hotspot_HumBreaches", "displayName": "Humidity"},
                {"field": meas_field("CC_Hotspot_Latency"), "queryRef": "_Measures.CC_Hotspot_Latency", "displayName": "Latency"}
            ]}},
            "sortDefinition": {"sort": [{"field": meas_field("CC_Hotspot_TempBreaches"), "direction": "Descending"}], "isDefaultSort": True}
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Excursion Hotspots: Storage Zones & Sensors'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Table of sensor devices and zones ranked by thermal breaches.'")}}]
        }
    }
})

write_vis("c_freight_carrier", {
    "$schema": VC_SCHEMA,
    "name": "c_freight_carrier",
    "position": {"x": 646, "y": 440, "z": 2000, "height": 268, "width": 618, "tabOrder": 2000},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [{"field": col_field("dim_carrier", "carrier_name"), "queryRef": "dim_carrier.carrier_name", "active": True}]},
                "Y": {"projections": [{"field": meas_field("CC_FreightPerPack_USD"), "queryRef": "_Measures.CC_FreightPerPack_USD", "displayName": "Freight $/Pack"}]}
            },
            "sortDefinition": {"sort": [{"field": meas_field("CC_FreightPerPack_USD"), "direction": "Ascending"}], "isDefaultSort": True}
        },
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Freight Cost per Pack ($) by Carrier'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Freight cost efficiency per pack by carrier.'")}}]
        }
    }
})

print("SUCCESS: Built ColdChain.pbip, ColdChain.SemanticModel, and ColdChain.Report (11 visuals).")
