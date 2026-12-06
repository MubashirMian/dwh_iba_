#!/usr/bin/env python3
"""
BI/build_irm_one_page.py
Builds ONE clean, single-page 16:9 (1280x720) IRM Executive Dashboard into BI/IRM.Report:
- Top: Navy Headline Banner + Snapshot Date (single-select) + Region Slicer
- Tier 1: 4 KPI Cards (Stockout Risk, Overstocked, 90d Expiry Risk $, FEFO Compliance %)
- Tier 2: Regional Stockout vs Overstock (left) + Warehouse FEFO Compliance % (right)
- Tier 3: Priority Exceptions Table (bottom-left) + 30/60/90d Expiry by Storage Band (bottom-right)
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
shutil.copy2(os.path.join(REF_BI, "StaticResources", "RegisteredResources", "SDIProfessional.json"),
             os.path.join(reg_dir, "SDIProfessional.json"))
shutil.copy2(os.path.join(REF_BI, "definition", "report.json"),
             os.path.join(RP_DIR, "definition", "report.json"))
shutil.copy2(os.path.join(REF_BI, "definition", "version.json"),
             os.path.join(RP_DIR, "definition", "version.json"))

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
        "displayName": "Inventory, Expiry & Replenishment",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{
                "properties": {
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#F3F5F8'"}}}}},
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

# HEADER: Navy Headline Banner + Snapshot Date (single-select) + Region
write_vis("headline", {
    "$schema": VC_SCHEMA,
    "name": "headline",
    "position": {"x": 16, "y": 12, "z": 1000, "height": 72, "width": 848, "tabOrder": 1000},
    "visual": {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [{
            "field": meas_field("IRM_HeadlineInsight_Text"),
            "queryRef": "_Measures.IRM_HeadlineInsight_Text"
        }]}}},
        "visualContainerObjects": {
            "title": [{"properties": {
                "show": lit("true"),
                "text": lit("'INVENTORY, EXPIRY & REPLENISHMENT  |  EXECUTIVE SUMMARY'"),
                "fontColor": solid("#A9BCD0"),
                "fontSize": lit("10D"),
                "bold": lit("true"),
                "alignment": lit("'left'")
            }}],
            "general": [{"properties": {"altText": lit("'Executive summary of stockout risk, overstock, expiry exposure, and FEFO compliance.'")}}],
            "background": [{"properties": {"show": lit("true"), "color": solid("#1B3A5C"), "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": solid("#1B3A5C"), "radius": lit("8D")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
            "padding": [{"properties": {"top": lit("6D"), "bottom": lit("6D"), "left": lit("10D"), "right": lit("10D")}}]
        },
        "objects": {
            "labels": [{"properties": {"color": solid("#FFFFFF"), "fontSize": lit("12D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}]
        }
    }
})

def make_slicer(name, x, w, z, tbl, col, title, alt, single_select=False):
    write_vis(name, {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": 12, "z": z, "height": 72, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [{"field": col_field(tbl, col), "queryRef": f"{tbl}.{col}", "active": True}]}}},
            "objects": {
                "data": [{"properties": {"mode": lit("'Dropdown'")}}],
                "header": [{"properties": {"show": lit("false")}}],
                "items": [{"properties": {"fontColor": solid("#1F2933"), "textSize": lit("10D")}}],
                "selection": [{"properties": {
                    "selectAllCheckboxEnabled": lit("false" if single_select else "true"),
                    "singleSelect": lit("true" if single_select else "false")
                }}]
            },
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontSize": lit("10D"), "fontColor": solid("#52606D")}}],
                "general": [{"properties": {"altText": lit(f"'{alt}'")}}]
            }
        }
    })

make_slicer("sl_storage_band", 876, 188, 1100, "dim_medicine", "storage_band", "Storage Band", "Filter by Storage Band")
make_slicer("sl_region", 1076, 188, 1200, "dim_warehouse", "region", "Region", "Filter by Warehouse Region")

# TIER 1: 4 KPI CARDS (y=96, h=92, w=303)
def make_kpi(name, x, z, measure, title, alt, accent_color="#1B3A5C"):
    write_vis(name, {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": 96, "z": z, "height": 92, "width": 303, "tabOrder": z},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [{"field": meas_field(measure), "queryRef": f"_Measures.{measure}"}]}}},
            "objects": {
                "labels": [{"properties": {"color": solid(accent_color), "fontSize": lit("26D"), "fontFamily": lit("'Segoe UI Semibold'")}}],
                "categoryLabels": [{"properties": {"show": lit("false")}}]
            },
            "visualContainerObjects": {
                "title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": solid("#52606D"), "fontSize": lit("11D"), "bold": lit("true"), "alignment": lit("'left'")}}],
                "general": [{"properties": {"altText": lit(f"'{alt}'")}}]
            }
        }
    })

make_kpi("kpi_stockout", 16, 1300, "StockoutRiskSKUs_Snapshot", "Stockout Risk (Target: 0)", "Count of SKU-warehouse pairs below safety stock days", "#C0392B")
make_kpi("kpi_overstock", 331, 1400, "OverstockSKUs_Snapshot", "Overstocked (Target: 0)", "Count of overstocked SKU-warehouse pairs", "#E08E0B")
make_kpi("kpi_expiry", 646, 1500, "AtRiskExpiryValue_90d_USD", "90d Expiry Risk (Target <=$50K)", "Financial value at COGS expiring within 90 days", "#C0392B")
make_kpi("kpi_fefo", 961, 1600, "FEFOComplianceRatePct", "FEFO Score (Target: 95%)", "First-Expired First-Out dispatch compliance rate", "#2E8B6E")

# TIER 2: ROOT-CAUSE DIAGNOSTICS (y=200, h=224)
write_vis("c_reg_balance", {
    "$schema": VC_SCHEMA,
    "name": "c_reg_balance",
    "position": {"x": 16, "y": 200, "z": 1700, "height": 224, "width": 640, "tabOrder": 1700},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {"queryState": {
            "Category": {"projections": [{"field": col_field("dim_warehouse", "region"), "queryRef": "dim_warehouse.region", "active": True}]},
            "Y": {"projections": [
                {"field": meas_field("StockoutRiskSKUs_Snapshot"), "queryRef": "_Measures.StockoutRiskSKUs_Snapshot", "displayName": "Stockout Risk SKUs"},
                {"field": meas_field("OverstockSKUs_Snapshot"), "queryRef": "_Measures.OverstockSKUs_Snapshot", "displayName": "Overstocked SKUs"}
            ]}
        }},
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Stockout vs Overstock by Region'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Regional comparison of stockout risk SKUs vs overstocked SKUs.'")}}]
        }
    }
})

write_vis("c_fefo_wh", {
    "$schema": VC_SCHEMA,
    "name": "c_fefo_wh",
    "position": {"x": 668, "y": 200, "z": 1800, "height": 224, "width": 596, "tabOrder": 1800},
    "visual": {
        "visualType": "clusteredBarChart",
        "query": {
            "queryState": {
                "Category": {"projections": [{"field": col_field("dim_warehouse", "warehouse_name"), "queryRef": "dim_warehouse.warehouse_name", "active": True}]},
                "Y": {"projections": [{"field": meas_field("FEFOComplianceRatePct"), "queryRef": "_Measures.FEFOComplianceRatePct", "displayName": "FEFO Compliance %"}]}
            },
            "sortDefinition": {"sort": [{"field": meas_field("FEFOComplianceRatePct"), "direction": "Ascending"}], "isDefaultSort": True}
        },
        "objects": {
            "labels": [{"properties": {"show": lit("true")}}]
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'FEFO Score by Warehouse'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Warehouse ranking by FEFO compliance score ascending.'")}}]
        }
    }
})

# TIER 3: ACTIONABLE EXCEPTIONS & EXPIRY BUCKETS (y=436, h=272)
write_vis("t_action", {
    "$schema": VC_SCHEMA,
    "name": "t_action",
    "position": {"x": 16, "y": 436, "z": 1900, "height": 272, "width": 848, "tabOrder": 1900},
    "visual": {
        "visualType": "tableEx",
        "query": {
            "queryState": {
                "Values": {"projections": [
                    {"field": col_field("dim_warehouse", "warehouse_name"), "queryRef": "dim_warehouse.warehouse_name", "displayName": "Warehouse"},
                    {"field": col_field("dim_medicine", "brand_name"), "queryRef": "dim_medicine.brand_name", "displayName": "Medicine"},
                    {"field": meas_field("AvailableQuantityPacks_Snapshot"), "queryRef": "_Measures.AvailableQuantityPacks_Snapshot", "displayName": "Available"},
                    {"field": meas_field("AvgDaysOfCover_Snapshot"), "queryRef": "_Measures.AvgDaysOfCover_Snapshot", "displayName": "Cover (d)"},
                    {"field": meas_field("BinUtilizationPct"), "queryRef": "_Measures.BinUtilizationPct", "displayName": "Bin %"},
                    {"field": meas_field("AtRiskExpiryValue_90d_USD"), "queryRef": "_Measures.AtRiskExpiryValue_90d_USD", "displayName": "Expiry Risk $"},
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
    "position": {"x": 876, "y": 436, "z": 2000, "height": 272, "width": 388, "tabOrder": 2000},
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
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit("true"), "text": lit("'Expiring Packs (30 / 60 / 90 Days)'"), "fontSize": lit("12D"), "bold": lit("true")}}],
            "general": [{"properties": {"altText": lit("'Stacked 30, 60, and 90-day near-expiry stock by storage band.'")}}]
        }
    }
})

print("SUCCESS: Built 1-Page Executive IRM Dashboard (11 visuals) in BI/IRM.Report.")
