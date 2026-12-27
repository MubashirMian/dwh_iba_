#!/usr/bin/env python3
"""
BI/build_irm_one_page.py
Builds the business-ready 1-page 16:9 (1280x720) IRM Executive Dashboard into BI/IRM.Report
matching ColdChain.pbip: Purple & Pink theme, Alert Red/Green KPIs with Target & Performance strips,
DATA STATUS (Latest Snapshot) card, and equal 618+618 grid alignment.
"""
import os
import json
import shutil

BI_DIR = r"C:\Users\dell\Pictures\datawarehouse dashboard\BI"
REF_BI = r"C:\Users\dell\Downloads\SDI_ONE_PAGE_styled_v10\BI\SDI.Report"
RP_DIR = os.path.join(BI_DIR, "IRM.Report")
PAGES_DIR = os.path.join(RP_DIR, "definition", "pages")
BM_DIR = os.path.join(RP_DIR, "definition", "bookmarks")

VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

for d in (PAGES_DIR, BM_DIR):
    if os.path.exists(d):
        shutil.rmtree(d)
os.makedirs(PAGES_DIR, exist_ok=True)

reg_dir = os.path.join(RP_DIR, "StaticResources", "RegisteredResources")
os.makedirs(reg_dir, exist_ok=True)
with open(os.path.join(REF_BI, "StaticResources", "RegisteredResources", "SDIProfessional.json"), "r", encoding="utf-8") as f:
    theme_txt = f.read()
theme_txt = (theme_txt
    .replace("#1B3A5C", "#5B21B6")
    .replace("#8FA9C4", "#EC4899")
    .replace("#C0392B", "#DC2626")
    .replace("#2E8B6E", "#059669")
    .replace("#F3F5F8", "#FAF5FF"))
with open(os.path.join(reg_dir, "SDIProfessional.json"), "w", encoding="utf-8") as f:
    f.write(theme_txt)

shutil.copy2(os.path.join(REF_BI, "definition", "report.json"), os.path.join(RP_DIR, "definition", "report.json"))
shutil.copy2(os.path.join(REF_BI, "definition", "version.json"), os.path.join(RP_DIR, "definition", "version.json"))

def lit(v):
    return {"expr": {"Literal": {"Value": v}}}

def solid(hex_color):
    return {"solid": {"color": lit(f"'{hex_color}'")}}

def col_field(tbl, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tbl}}, "Property": col}}

def meas_field(m):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": m}}

PAGE_NAME = "page_01_irm_executive"
P_DIR = os.path.join(PAGES_DIR, PAGE_NAME)
V_DIR = os.path.join(P_DIR, "visuals")
os.makedirs(V_DIR, exist_ok=True)

with open(os.path.join(P_DIR, "page.json"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": PAGE_SCHEMA,
        "name": PAGE_NAME,
        "displayName": "Inventory & Expiry Performance",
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

with open(os.path.join(PAGES_DIR, "pages.json"), "w", encoding="utf-8") as f:
    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [PAGE_NAME],
        "activePageName": PAGE_NAME
    }, f, indent=2)

def write_vis(name, cfg):
    d = os.path.join(V_DIR, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "visual.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

# HEADER: Banner (w=664) + DATA STATUS (w=172) + Storage Band (w=188) + Region (w=188)
write_vis("headline", {
    "$schema": VC_SCHEMA,
    "name": "headline",
    "position": {"x": 16, "y": 12, "z": 1000, "height": 64, "width": 664, "tabOrder": 1000},
    "visual": {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [{
            "field": meas_field("IRM_HeadlineInsight_Text"),
            "queryRef": "_Measures.IRM_HeadlineInsight_Text"
        }]}}},
        "visualContainerObjects": {
            "title": [{"properties": {
                "show": lit("true"),
                "text": lit("'INVENTORY & EXPIRY PERFORMANCE'"),
                "fontColor": solid("#FBCFE8"),
                "fontSize": lit("10D"),
                "bold": lit("true"),
                "alignment": lit("'left'")
            }}],
            "general": [{"properties": {"altText": lit("'Executive summary of stockout risk, overstock, expiry exposure, and FEFO compliance.'")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#5B21B6"), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": solid("#5B21B6"), "radius": lit("8D")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "padding": [{"properties": {"top": lit("6D"), "bottom": lit("6D"), "left": lit("10D"), "right": lit("10D")}}]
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
        "query": {"queryState": {"Values": {"projections": [{"field": meas_field("IRM_LastRefresh_Text"), "queryRef": "_Measures.IRM_LastRefresh_Text"}]}}},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'DATA STATUS'"), "fontColor": solid("#5B21B6"), "fontSize": lit("9D"), "bold": lit("true")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#FFFFFF"), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": solid("#E9D5FF"), "radius": lit("8D")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "general": [{"properties": {"altText": lit("'Latest inventory snapshot date.'")}}]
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

make_slicer("sl_storage_band", 876, 188, 1100, "dim_medicine", "storage_band", "Storage Band", "Filter by Storage Band")
make_slicer("sl_region", 1076, 188, 1200, "dim_warehouse", "region", "Region", "Filter by Warehouse Region")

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

make_kpi("kpi_stockout", 16, 1300, "StockoutRiskSKUs_Snapshot", "IRM_Stockout_Perf", "Stockout Risk SKUs", "Count of SKU-warehouse pairs below safety stock days", "#DC2626")
make_kpi("kpi_overstock", 331, 1400, "OverstockSKUs_Snapshot", "IRM_Overstock_Perf", "Overstocked SKUs", "Count of overstocked SKU-warehouse pairs", "#DC2626")
make_kpi("kpi_expiry", 646, 1500, "AtRiskExpiryValue_90d_USD", "IRM_Expiry_Perf", "90d Expiry Risk $", "Financial value at COGS expiring within 90 days", "#DC2626")
make_kpi("kpi_fefo", 961, 1600, "FEFOComplianceRatePct", "IRM_FEFO_Perf", "FEFO Score %", "First-Expired First-Out dispatch compliance rate", "#059669")

# TIER 2: Equal 618+618 alignment
write_vis("c_reg_balance", {
    "$schema": VC_SCHEMA,
    "name": "c_reg_balance",
    "position": {"x": 16, "y": 204, "z": 1700, "height": 224, "width": 618, "tabOrder": 1700},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {"queryState": {
            "Category": {"projections": [{"field": col_field("dim_warehouse", "region"), "queryRef": "dim_warehouse.region", "active": True}]},
            "Y": {"projections": [
                {"field": meas_field("StockoutRiskSKUs_Snapshot"), "queryRef": "_Measures.StockoutRiskSKUs_Snapshot", "displayName": "Stockout Risk"},
                {"field": meas_field("OverstockSKUs_Snapshot"), "queryRef": "_Measures.OverstockSKUs_Snapshot", "displayName": "Overstocked"}
            ]}
        }},
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Stockout vs Overstock by Region (Purple: Stockout | Pink: Overstock)'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Regional comparison of stockout risk SKUs vs overstocked SKUs.'")}}]
        }
    }
})

write_vis("c_fefo_wh", {
    "$schema": VC_SCHEMA,
    "name": "c_fefo_wh",
    "position": {"x": 646, "y": 204, "z": 1800, "height": 224, "width": 618, "tabOrder": 1800},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [{"field": col_field("dim_warehouse", "warehouse_name"), "queryRef": "dim_warehouse.warehouse_name", "active": True}]},
                "Y": {"projections": [{"field": meas_field("FEFOComplianceRatePct"), "queryRef": "_Measures.FEFOComplianceRatePct", "displayName": "FEFO Score %"}]}
            },
            "sortDefinition": {"sort": [{"field": meas_field("FEFOComplianceRatePct"), "direction": "Ascending"}], "isDefaultSort": True}
        },
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'FEFO Compliance Score by Warehouse (Target: 95%)'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Warehouse ranking by FEFO compliance score ascending.'")}}]
        }
    }
})

# TIER 3: Equal 618+618 alignment
write_vis("t_action", {
    "$schema": VC_SCHEMA,
    "name": "t_action",
    "position": {"x": 16, "y": 440, "z": 1900, "height": 268, "width": 618, "tabOrder": 1900},
    "visual": {
        "visualType": "tableEx",
        "query": {
            "queryState": {
                "Values": {"projections": [
                    {"field": col_field("dim_warehouse", "warehouse_name"), "queryRef": "dim_warehouse.warehouse_name", "displayName": "Warehouse"},
                    {"field": col_field("dim_medicine", "brand_name"), "queryRef": "dim_medicine.brand_name", "displayName": "Medicine"},
                    {"field": meas_field("AvgDaysOfCover_Snapshot"), "queryRef": "_Measures.AvgDaysOfCover_Snapshot", "displayName": "Cover"},
                    {"field": meas_field("AtRiskExpiryValue_90d_USD"), "queryRef": "_Measures.AtRiskExpiryValue_90d_USD", "displayName": "Expiry $"},
                    {"field": meas_field("RecommendedReorderPacks_Snapshot"), "queryRef": "_Measures.RecommendedReorderPacks_Snapshot", "displayName": "Reorder"},
                    {"field": meas_field("IRM_Action_Label"), "queryRef": "_Measures.IRM_Action_Label", "displayName": "Action"}
                ]}
            },
            "sortDefinition": {"sort": [{"field": meas_field("AtRiskExpiryValue_90d_USD"), "direction": "Descending"}], "isDefaultSort": True}
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Action Required: Stockouts & Expiring SKUs'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Exception table of warehouse-SKU pairs ranked by near-expiry COGS exposure.'")}}]
        }
    }
})

write_vis("c_expiry_buckets", {
    "$schema": VC_SCHEMA,
    "name": "c_expiry_buckets",
    "position": {"x": 646, "y": 440, "z": 2000, "height": 268, "width": 618, "tabOrder": 2000},
    "visual": {
        "visualType": "barChart",
        "query": {
            "queryState": {
                "Category": {"projections": [{"field": col_field("dim_medicine", "storage_band"), "queryRef": "dim_medicine.storage_band", "active": True}]},
                "Y": {"projections": [
                    {"field": meas_field("AtRiskExpiryPacks_Under30d"), "queryRef": "_Measures.AtRiskExpiryPacks_Under30d", "displayName": "<=30d"},
                    {"field": meas_field("AtRiskExpiryPacks_31to60d"), "queryRef": "_Measures.AtRiskExpiryPacks_31to60d", "displayName": "31-60d"},
                    {"field": meas_field("AtRiskExpiryPacks_61to90d"), "queryRef": "_Measures.AtRiskExpiryPacks_61to90d", "displayName": "61-90d"}
                ]}
            }
        },
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Expiring Packs by Storage Band (30 / 60 / 90 Days)'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Stacked 30, 60, and 90-day near-expiry stock by storage band.'")}}]
        }
    }
})

print("SUCCESS: Built Purple/Pink IRM Executive Dashboard in BI/IRM.Report.")
