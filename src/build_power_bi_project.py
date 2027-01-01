"""Build a self-contained PBIP demo from the project's documented summary CSVs."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import uuid
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "powerbi" / "SaaS_Revenue_Analytics"
REPORT = OUTPUT.with_name("SaaS_Revenue_Analytics.Report")
MODEL = OUTPUT.with_name("SaaS_Revenue_Analytics.SemanticModel")

SAAS_SOURCE = ROOT / "reports" / "power_bi_kpis.csv"
TELCO_SOURCE = ROOT / "reports" / "power_bi_real_churn_by_contract.csv"
PAGE_IDS = {
    "saas": "ba32d079c4fd40aabb31",
    "telco": "750090982a9441f88cd8",
}
VISUAL_IDS = {
    "saas_title": "14e90dd90f0947318e25",
    "saas_disclaimer": "7e12e618d76841a69940",
    "saas_mrr_title": "8cb43e6b9c8e46208648",
    "saas_mrr_chart": "8ee7b0894b6644f1ad92",
    "saas_movement_title": "d8227bd389d54e2298e1",
    "saas_movement_chart": "dd7564593ce64897b314",
    "telco_title": "9943e7aca5ca4abea83c",
    "telco_disclaimer": "ad7d625a4e36478ba015",
    "telco_contract_chart": "b2fab6c725d5430591e9",
    "telco_source_note": "ca276a40fbcb4e9aa047",
}

SAAS_TYPES = {
    "reporting_month": ("dateTime", "date"),
    "active_customers": ("int64", "int64"),
    "active_subscriptions": ("int64", "int64"),
    "mrr": ("double", "number"),
    "new_mrr": ("double", "number"),
    "expansion_mrr": ("double", "number"),
    "contraction_mrr": ("double", "number"),
    "churned_mrr": ("double", "number"),
    "new_customers": ("int64", "int64"),
    "lost_customers": ("int64", "int64"),
    "customer_churn_pct": ("double", "number"),
    "revenue_churn_pct": ("double", "number"),
    "net_new_mrr": ("double", "number"),
    "opening_mrr": ("double", "number"),
    "bridge_closing_mrr": ("double", "number"),
    "bridge_variance": ("double", "number"),
}
TELCO_TYPES = {
    "Contract": ("string", "text"),
    "customers": ("int64", "int64"),
    "churned_customers": ("int64", "int64"),
    "average_monthly_charges": ("double", "number"),
    "average_tenure_months": ("double", "number"),
    "customer_churn_pct": ("double", "number"),
}


def lineage_tag(key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"saas-revenue-subscription-analytics/{key}"))


def read_csv(path: Path, expected: dict[str, tuple[str, str]]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or any(column not in reader.fieldnames for column in expected):
            raise ValueError(f"{path} does not contain the expected columns.")
        return list(reader)


def m_literal(value: str, column: str, data_type: str) -> str:
    if data_type == "date":
        year, month, day = (int(part) for part in value[:10].split("-"))
        return f"#date({year}, {month}, {day})"
    if data_type in {"int64", "number"}:
        number = float(value)
        return str(int(number)) if data_type == "int64" else format(number, ".15g")
    return '"' + value.replace('"', '""') + '"'


def m_table(rows: list[dict[str, str]], schema: dict[str, tuple[str, str]]) -> str:
    columns = list(schema)
    column_list = ", ".join(json.dumps(column) for column in columns)
    row_list = ",\n".join(
        "    {" + ", ".join(m_literal(row[column], column, schema[column][1]) for column in columns) + "}"
        for row in rows
    )
    type_pairs = ", ".join(
        "{" + json.dumps(column) + ", " + {
            "date": "type date",
            "int64": "Int64.Type",
            "number": "type number",
            "text": "type text",
        }[kind] + "}"
        for column, (_, kind) in schema.items()
    )
    return (
        "let\n"
        f"    Source = #table({{{column_list}}}, {{\n{row_list}\n    }}),\n"
        f"    Typed = Table.TransformColumnTypes(Source, {{{type_pairs}}})\n"
        "in\n"
        "    Typed"
    )


def tmdl_table(
    name: str,
    schema: dict[str, tuple[str, str]],
    rows: list[dict[str, str]],
    measures: list[tuple[str, str, str]],
) -> str:
    lines = [f"table '{name}'", f"\tlineageTag: {lineage_tag(f'table:{name}')}"]
    for column, (data_type, _) in schema.items():
        lines.extend(
            [
                "",
                f"\tcolumn '{column}'",
                f"\t\tdataType: {data_type}",
                f"\t\tlineageTag: {lineage_tag(f'column:{name}:{column}')}",
                "\t\tsummarizeBy: none",
                f"\t\tsourceColumn: {column}",
                "",
                "\t\tannotation SummarizationSetBy = Automatic",
            ]
        )
    for measure, expression, format_string in measures:
        lines.extend(
            [
                "",
                f"\tmeasure '{measure}' = {expression}",
                f"\t\tformatString: {format_string}",
                f"\t\tlineageTag: {lineage_tag(f'measure:{name}:{measure}')}",
            ]
        )
    lines.extend(
        [
            "",
            f"\tpartition '{name}' = m",
            "\t\tmode: import",
            "\t\tsource =",
            *("\t\t\t\t" + line for line in m_table(rows, schema).splitlines()),
            "",
            "\tannotation PBI_ResultType = Table",
            "",
        ]
    )
    return "\n".join(lines)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def visual_folder(page_id: str, visual: dict[str, Any]) -> None:
    visual_id = visual["name"]
    write_json(REPORT / "definition" / "pages" / page_id / "visuals" / visual_id / "visual.json", visual)


def text_visual(name: str, x: int, y: int, width: int, height: int, text: str, size: int, color: str) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": 5000, "height": height, "width": width, "tabOrder": 5000},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [{
                    "properties": {
                        "paragraphs": [{
                            "textRuns": [{
                                "value": text,
                                "textStyle": {
                                    "fontFamily": "Segoe UI",
                                    "fontSize": f"{size}pt",
                                    "color": color,
                                    "fontWeight": "bold" if size > 15 else "normal",
                                },
                            }]
                        }]
                    }
                }]
            },
            "drillFilterOtherVisuals": True,
        },
    }


def field(entity: str, property_name: str, measure: bool = False) -> dict[str, Any]:
    kind = "Measure" if measure else "Column"
    return {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": property_name}}


def chart_visual(
    visual_id: str,
    kind: str,
    x: int,
    y: int,
    width: int,
    height: int,
    entity: str,
    category: str,
    values: list[str],
    sort_direction: str = "Ascending",
) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": visual_id,
        "position": {"x": x, "y": y, "z": 1000, "height": height, "width": width, "tabOrder": 1000},
        "visual": {
            "visualType": kind,
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [{
                            "field": field(entity, category),
                            "queryRef": f"{entity}.{category}",
                            "active": True,
                        }]
                    },
                    "Y": {
                        "projections": [{
                            "field": field(entity, value, measure=True),
                            "queryRef": f"{entity}.{value}",
                        } for value in values]
                    },
                },
                "sortDefinition": {
                    "sort": [{
                        "field": field(entity, category),
                        "direction": sort_direction,
                    }]
                },
            },
            "drillFilterOtherVisuals": True,
        },
    }


def page(page_id: str, display_name: str) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": page_id,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
    }


def create_model(saas_rows: list[dict[str, str]], telco_rows: list[dict[str, str]]) -> None:
    definition = MODEL / "definition"
    (definition / "tables").mkdir(parents=True, exist_ok=True)
    (definition / "cultures").mkdir(parents=True, exist_ok=True)
    (definition / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n", encoding="utf-8")
    (definition / "cultures" / "en-US.tmdl").write_text("cultureInfo en-US\n", encoding="utf-8")
    (definition / "model.tmdl").write_text(
        "model Model\n"
        "\tculture: en-US\n"
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tdiscourageImplicitMeasures\n"
        "\tsourceQueryCulture: en-US\n\n"
        "ref table 'SaaS KPIs'\n"
        "ref table 'Public Contract Churn'\n"
        "ref cultureInfo en-US\n",
        encoding="utf-8",
    )
    saas_measures = [
        ("MRR", "SUM('SaaS KPIs'[mrr])", "$#,0.00;($#,0.00);-"),
        ("New MRR", "SUM('SaaS KPIs'[new_mrr])", "$#,0.00;($#,0.00);-"),
        ("Expansion MRR", "SUM('SaaS KPIs'[expansion_mrr])", "$#,0.00;($#,0.00);-"),
        ("Contraction MRR", "SUM('SaaS KPIs'[contraction_mrr])", "$#,0.00;($#,0.00);-"),
        ("Churned MRR", "SUM('SaaS KPIs'[churned_mrr])", "$#,0.00;($#,0.00);-"),
        ("Contraction MRR Outflow", "-[Contraction MRR]", "$#,0.00;($#,0.00);-"),
        ("Churned MRR Outflow", "-[Churned MRR]", "$#,0.00;($#,0.00);-"),
    ]
    telco_measures = [
        (
            "Customer Churn %",
            "DIVIDE(SUM('Public Contract Churn'[churned_customers]), SUM('Public Contract Churn'[customers])) * 100",
            "0.0",
        ),
    ]
    (definition / "tables" / "SaaS KPIs.tmdl").write_text(
        tmdl_table("SaaS KPIs", SAAS_TYPES, saas_rows, saas_measures), encoding="utf-8"
    )
    (definition / "tables" / "Public Contract Churn.tmdl").write_text(
        tmdl_table("Public Contract Churn", TELCO_TYPES, telco_rows, telco_measures), encoding="utf-8"
    )
    write_json(MODEL / "definition.pbism", {"version": "4.2", "settings": {"qnaEnabled": False}})


def create_report() -> None:
    page_saas = PAGE_IDS["saas"]
    page_telco = PAGE_IDS["telco"]
    definition = REPORT / "definition"
    write_json(
        REPORT / "definition.pbir",
        {"version": "4.0", "datasetReference": {"byPath": {"path": "../SaaS_Revenue_Analytics.SemanticModel"}}},
    )
    write_json(
        definition / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.3.0/schema.json",
            "settings": {
                "exportDataMode": "AllowSummarized",
                "defaultDrillFilterOtherVisuals": True,
                "allowChangeFilterTypes": True,
                "useEnhancedTooltips": True,
            },
        },
    )
    write_json(
        definition / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )
    write_json(definition / "pages" / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [page_saas, page_telco],
        "activePageName": page_saas,
    })
    write_json(definition / "pages" / page_saas / "page.json", page(page_saas, "SaaS Demo"))
    write_json(definition / "pages" / page_telco / "page.json", page(page_telco, "Public Telco Churn"))

    for visual in [
        text_visual(VISUAL_IDS["saas_title"], 32, 18, 1210, 48, "SaaS Revenue | Demo Dataset", 25, "#12304A"),
        text_visual(VISUAL_IDS["saas_disclaimer"], 34, 65, 1200, 35, "Synthetic project summary data - not Stripe production data; movement is shown as supplied in the monthly summary.", 11, "#526579"),
    ]:
        visual_folder(page_saas, visual)
    visual_folder(page_saas, text_visual(
        VISUAL_IDS["saas_mrr_title"], 32, 103, 1200, 24, "Monthly Recurring Revenue", 13, "#263E53",
    ))
    visual_folder(page_saas, chart_visual(
        VISUAL_IDS["saas_mrr_chart"], "lineChart", 30, 127, 1220, 245,
        "SaaS KPIs", "reporting_month", ["MRR"],
    ))
    visual_folder(page_saas, text_visual(
        VISUAL_IDS["saas_movement_title"], 32, 380, 1200, 24, "Monthly MRR Movements", 13, "#263E53",
    ))
    visual_folder(page_saas, chart_visual(
        VISUAL_IDS["saas_movement_chart"], "clusteredColumnChart", 30, 404, 1220, 282,
        "SaaS KPIs", "reporting_month",
        ["New MRR", "Expansion MRR", "Contraction MRR Outflow", "Churned MRR Outflow"],
    ))

    for visual in [
        text_visual(VISUAL_IDS["telco_title"], 32, 18, 1210, 48, "Customer Churn | Public Telco Dataset", 25, "#12304A"),
        text_visual(VISUAL_IDS["telco_disclaimer"], 34, 65, 1200, 48, "Public Telco churn benchmark only. It is not SaaS subscription revenue and is not included in MRR, CAC, or LTV.", 11, "#526579"),
    ]:
        visual_folder(page_telco, visual)
    visual_folder(page_telco, chart_visual(
        VISUAL_IDS["telco_contract_chart"], "barChart", 30, 126, 780, 540,
        "Public Contract Churn", "Contract", ["Customer Churn %"], "Descending",
    ))
    visual_folder(page_telco, text_visual(
        VISUAL_IDS["telco_source_note"], 845, 185, 390, 160,
        "Source: project's public Telco churn summary.\n\nCustomer churn is churned customers divided by customers within each contract group.",
        15, "#263E53",
    ))


def main(replace_existing: bool = False) -> None:
    saas_rows = read_csv(SAAS_SOURCE, SAAS_TYPES)
    telco_rows = read_csv(TELCO_SOURCE, TELCO_TYPES)
    if not saas_rows or not telco_rows:
        raise ValueError("The Power BI summary sources must not be empty.")
    if not any(row["reporting_month"] for row in saas_rows):
        raise ValueError("The SaaS KPI summary has no reporting months.")
    project_file = OUTPUT.with_suffix(".pbip")
    if (project_file.exists() or REPORT.exists() or MODEL.exists()) and not replace_existing:
        raise FileExistsError("Power BI project output already exists; refusing to overwrite it.")
    if replace_existing:
        for path in (REPORT, MODEL):
            if path.exists():
                shutil.rmtree(path)
        if project_file.exists():
            project_file.unlink()
    create_model(saas_rows, telco_rows)
    create_report()
    write_json(
        project_file,
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": "SaaS_Revenue_Analytics.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    print(f"Created self-contained PBIP project: {project_file}")
    print(f"Embedded {len(saas_rows)} synthetic SaaS KPI rows and {len(telco_rows)} public Telco contract rows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace only this generator's existing PBIP project outputs.",
    )
    main(replace_existing=parser.parse_args().replace)
