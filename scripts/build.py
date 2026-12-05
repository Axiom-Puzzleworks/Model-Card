#!/usr/bin/env python3
"""
Render a model card instance (YAML or JSON) into Word, Excel, Markdown, and JSON.

model-card.instance.yaml is the single source of truth for a model's card. Every
other format is generated from it by this script — never edit a generated Word,
Excel, or Markdown file directly; edit the instance and re-run this script.

Usage:
    python3 build.py <instance.yaml> [--schema model-card.schema.json] [--out-dir OUT]
                      [--formats docx,xlsx,md,json]

Run against the blank instance to produce a guided, fillable template in each
format. Run against a completed instance to produce that model's actual card in
each format.
"""
import argparse
import json
import re
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

NAVY = "1F3864"
ACCENT = "2E74B5"
LIGHT = "DCE6F1"

SECTION_TITLES = {
    "model_identity": "Model Identity & Release Status",
    "ownership": "Ownership, Accountability & Approvals",
    "pedigree": "Model Pedigree & Scope",
    "intended_use": "Intended Use, Users & Out-of-Scope Use",
    "data_provenance": "Data & Content Provenance",
    "training_record": "Training & Adaptation Record",
    "evaluation": "Evaluation & Test, Evaluation, Verification and Validation (TEVV)",
    "risk_and_controls": "Risks - Safety, Fairness, Privacy, Security",
    "human_oversight": "Human Oversight & Deployment Controls",
    "monitoring": "Monitoring, Incidents, Updates & Retirement",
    "environmental_footprint": "Environmental & Operational Footprint",
    "evidence_index": "Evidence Index",
    "high_risk_system_addendum": "High-Risk System Addendum (only if applicable)",
    "assurance": "Assurance Review Record",
}
SECTION_ORDER = list(SECTION_TITLES.keys())


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #

def load_schema(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_instance(path):
    with open(path, encoding="utf-8") as f:
        if str(path).endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def get(instance, path_parts, default=None):
    cur = instance
    for p in path_parts:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur


def is_filled(value):
    if value in (None, "", 0, False, [], {}):
        return False
    return True


# --------------------------------------------------------------------------- #
# Markdown renderer — public-visibility fields only, Hugging-Face-style
# --------------------------------------------------------------------------- #

def render_markdown(schema, instance):
    mi = instance.get("model_identity", {})
    ped = instance.get("pedigree", {})
    lines = []
    lines.append("---")
    if is_filled(mi.get("model_name")):
        lines.append(f"model_name: {mi['model_name']}")
    if is_filled(ped.get("license")):
        lines.append(f"license: {ped['license']}")
    if is_filled(mi.get("version")):
        lines.append(f"version: {mi['version']}")
    if is_filled(ped.get("base_models")):
        lines.append("base_model:")
        for b in ped["base_models"]:
            lines.append(f"  - {b}")
    if is_filled(ped.get("languages")):
        lines.append("language:")
        for l in ped["languages"]:
            lines.append(f"  - {l}")
    if is_filled(ped.get("modality")):
        lines.append(f"pipeline_tag: {ped['modality'][0]}")
    lines.append("---")
    lines.append("")
    lines.append(f"# {mi.get('model_name') or 'Model Card'}")
    lines.append("")

    def pub(section_key, field_key):
        fs = schema["properties"][section_key]["properties"].get(field_key, {})
        return fs.get("x-visibility") == "public"

    def emit_scalar(label, value):
        if is_filled(value):
            lines.append(f"**{label}:** {value}")
            lines.append("")

    def emit_list(label, values):
        if is_filled(values):
            lines.append(f"**{label}:**")
            lines.append("")
            for v in values:
                if isinstance(v, dict):
                    lines.append("- " + ", ".join(f"{k}: {vv}" for k, vv in v.items() if is_filled(vv)))
                else:
                    lines.append(f"- {v}")
            lines.append("")

    def emit_dict(label, d):
        if is_filled(d):
            lines.append(f"**{label}:**")
            lines.append("")
            for k, v in d.items():
                if is_filled(v):
                    lines.append(f"- {k.replace('_', ' ').capitalize()}: {v}")
            lines.append("")

    for section_key in SECTION_ORDER:
        if section_key == "high_risk_system_addendum":
            continue  # internal/system-level content, never published on the model's own public card
        section_data = instance.get(section_key, {})
        section_schema = schema["properties"].get(section_key, {}).get("properties", {})
        public_fields = [k for k in section_schema if section_schema[k].get("x-visibility") == "public"]
        if not any(is_filled(section_data.get(k)) for k in public_fields):
            continue
        lines.append(f"## {SECTION_TITLES[section_key]}")
        lines.append("")
        for field_key in section_schema:
            if field_key not in public_fields:
                continue
            value = section_data.get(field_key)
            label = field_key.replace("_", " ").capitalize()
            if isinstance(value, list):
                emit_list(label, value)
            elif isinstance(value, dict):
                emit_dict(label, value)
            else:
                emit_scalar(label, value)

    return "\n".join(lines).rstrip() + "\n"


# --------------------------------------------------------------------------- #
# JSON renderers
# --------------------------------------------------------------------------- #

def render_json_full(instance):
    return json.dumps(instance, indent=2, ensure_ascii=False)


def filter_public(schema, instance):
    out = {}
    for section_key, section_data in instance.items():
        if section_key == "schema_version":
            continue
        if section_key not in schema["properties"]:
            continue
        section_schema = schema["properties"][section_key].get("properties", {})
        filtered = {}
        for field_key, value in (section_data or {}).items():
            fs = section_schema.get(field_key, {})
            if fs.get("x-visibility") == "public" and is_filled(value):
                filtered[field_key] = value
        if filtered:
            out[section_key] = filtered
    return out


def render_json_public(schema, instance):
    return json.dumps(filter_public(schema, instance), indent=2, ensure_ascii=False)


# --------------------------------------------------------------------------- #
# Word renderer
# --------------------------------------------------------------------------- #

def render_docx(schema, instance, path):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    mi = instance.get("model_identity", {})
    title = doc.add_heading(mi.get("model_name") or "Model Card", level=0)
    title.runs[0].font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

    sub = doc.add_paragraph()
    sub_run = sub.add_run(
        f"Model ID: {mi.get('model_id') or '—'}   |   Version: {mi.get('version') or '—'}   |   "
        f"Status: {mi.get('lifecycle_status') or '—'}   |   Risk tier: {mi.get('risk_tier') or '—'}"
    )
    sub_run.italic = True

    # Approval table
    approval = get(instance, ["ownership", "approval"], {}) or {}
    reviewers = get(instance, ["ownership", "reviewers"], {}) or {}
    doc.add_heading("Approval Record", level=1)
    t = doc.add_table(rows=1, cols=2)
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    hdr[0].text, hdr[1].text = "Field", "Value"
    approval_rows = [
        ("Business owner", get(instance, ["ownership", "business_owner"]) or "—"),
        ("Technical owner", get(instance, ["ownership", "technical_owner"]) or "—"),
        ("Legal reviewer", reviewers.get("legal") or "—"),
        ("Privacy reviewer", reviewers.get("privacy") or "—"),
        ("Security reviewer", reviewers.get("security") or "—"),
        ("Responsible AI reviewer", reviewers.get("responsible_ai") or "—"),
        ("Approval status", approval.get("status") or "—"),
        ("Approval date", approval.get("date") or "—"),
        ("Approval scope", approval.get("scope") or "—"),
        ("Next review due", approval.get("next_review_due") or "—"),
    ]
    for label, value in approval_rows:
        row = t.add_row().cells
        row[0].text, row[1].text = label, str(value)

    for section_key in SECTION_ORDER:
        if section_key == "ownership":
            continue  # already rendered above as the approval table
        section_data = instance.get(section_key, {}) or {}
        section_schema = schema["properties"].get(section_key, {}).get("properties", {})
        if section_key == "high_risk_system_addendum" and not section_data.get("applicable"):
            continue

        doc.add_heading(SECTION_TITLES[section_key], level=1)
        desc = schema["properties"].get(section_key, {}).get("description", "")
        if desc:
            note = doc.add_paragraph()
            note_run = note.add_run(desc)
            note_run.italic = True
            note_run.font.size = Pt(9)
            note_run.font.color.rgb = RGBColor(0x2E, 0x74, 0xB5)

        for field_key, field_schema in section_schema.items():
            value = section_data.get(field_key)
            if not is_filled(value):
                continue
            label = field_key.replace("_", " ").capitalize()
            p_head = doc.add_paragraph()
            p_head.add_run(f"{label}: ").bold = True

            if isinstance(value, list) and value and isinstance(value[0], dict):
                cols = list(value[0].keys())
                tbl = doc.add_table(rows=1, cols=len(cols))
                tbl.style = "Light Grid Accent 1"
                for i, c in enumerate(cols):
                    tbl.rows[0].cells[i].text = c.replace("_", " ").capitalize()
                for item in value:
                    row = tbl.add_row().cells
                    for i, c in enumerate(cols):
                        row[i].text = str(item.get(c, ""))
            elif isinstance(value, list):
                for v in value:
                    doc.add_paragraph(str(v), style="List Bullet")
            elif isinstance(value, dict):
                for k, v in value.items():
                    if is_filled(v):
                        doc.add_paragraph(f"{k.replace('_', ' ').capitalize()}: {v}", style="List Bullet")
            else:
                p_head.add_run(str(value))

    doc.save(path)


# --------------------------------------------------------------------------- #
# Excel renderer
# --------------------------------------------------------------------------- #

def render_xlsx(schema, instance, path):
    wb = Workbook()
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_header(ws, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.fill = PatternFill("solid", fgColor=NAVY)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.row_dimensions[1].height = 26

    # Overview tab
    ws = wb.active
    ws.title = "Overview"
    mi = instance.get("model_identity", {})
    ws["A1"] = mi.get("model_name") or "Model Card"
    ws["A1"].font = Font(bold=True, size=16, color=NAVY)
    ws.merge_cells("A1:C1")
    fields = [
        ("Model ID", mi.get("model_id")),
        ("Version", mi.get("version")),
        ("Lifecycle status", mi.get("lifecycle_status")),
        ("Risk tier", mi.get("risk_tier")),
        ("Confidentiality", mi.get("confidentiality")),
        ("Business owner", get(instance, ["ownership", "business_owner"])),
        ("Technical owner", get(instance, ["ownership", "technical_owner"])),
        ("Approval status", get(instance, ["ownership", "approval", "status"])),
    ]
    r = 3
    for label, value in fields:
        ws.cell(row=r, column=1, value=label).font = Font(bold=True)
        ws.cell(row=r, column=2, value=value or "")
        r += 1
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 40

    # One tab per section
    ENUM_DV_CACHE = {}
    for section_key in SECTION_ORDER:
        title = SECTION_TITLES[section_key][:31]  # Excel sheet-name limit
        sws = wb.create_sheet(title)
        headers = ["Field", "Value", "Required?", "Visibility", "Guidance"]
        for i, h in enumerate(headers, start=1):
            sws.cell(row=1, column=i, value=h)
        style_header(sws, len(headers))

        section_schema = schema["properties"].get(section_key, {})
        props = section_schema.get("properties", {})
        req_list = section_schema.get("required", [])
        section_data = instance.get(section_key, {}) or {}

        row_i = 2
        for field_key, field_schema in props.items():
            required = "Required" if field_key in req_list else "Conditional"
            visibility = field_schema.get("x-visibility", "")
            guidance = field_schema.get("x-guidance") or field_schema.get("description", "")
            value = section_data.get(field_key)

            if isinstance(value, (list, dict)):
                value_str = json.dumps(value, ensure_ascii=False) if is_filled(value) else ""
            else:
                value_str = value if value is not None else ""

            sws.cell(row=row_i, column=1, value=field_key).font = Font(bold=True, size=10)
            vcell = sws.cell(row=row_i, column=2, value=value_str)
            sws.cell(row=row_i, column=3, value=required)
            sws.cell(row=row_i, column=4, value=visibility)
            gcell = sws.cell(row=row_i, column=5, value=guidance)
            for c in range(1, 6):
                cc = sws.cell(row=row_i, column=c)
                cc.border = border
                cc.alignment = Alignment(wrap_text=True, vertical="top")
                if c != 1:
                    cc.font = Font(size=10)
                if row_i % 2 == 0:
                    cc.fill = PatternFill("solid", fgColor=LIGHT)

            enum = field_schema.get("enum")
            if enum:
                key = tuple(enum)
                if key not in ENUM_DV_CACHE:
                    dv = DataValidation(type="list", formula1='"' + ",".join(enum) + '"', allow_blank=True)
                    sws.add_data_validation(dv)
                    ENUM_DV_CACHE[key] = dv
                ENUM_DV_CACHE[key].add(vcell)

            if field_schema.get("x-guidance"):
                vcell.comment = Comment(field_schema["x-guidance"][:512], "Model Card Template")

            row_i += 1

        sws.column_dimensions["A"].width = 26
        sws.column_dimensions["B"].width = 40
        sws.column_dimensions["C"].width = 12
        sws.column_dimensions["D"].width = 14
        sws.column_dimensions["E"].width = 55
        sws.freeze_panes = "A2"
        sws.auto_filter.ref = f"A1:E{row_i-1}"
        # per-cache DataValidation objects need re-adding per sheet — openpyxl DVs are sheet-scoped
        ENUM_DV_CACHE.clear()

    # Instructions tab
    iws = wb.create_sheet("Instructions", 1)
    iws["A1"] = "How to use this workbook"
    iws["A1"].font = Font(bold=True, size=14, color=NAVY)
    instructions = [
        "Each tab after this one is one section of the model card. Fill in the Value column; leave everything else as-is.",
        "Fields marked Required in the Required? column must be filled in before this card is complete.",
        "Where a dropdown is available, choose one of the listed options rather than typing a free-text value.",
        "The Guidance column explains what each field is asking for. Hover over a Value cell for a short version of the same guidance.",
        "Fields shown as JSON text (curly braces or square brackets) hold structured, multi-part data. They are easiest to edit in the YAML master this workbook was generated from — ask the technical owner for that file if you need to add or change one of these.",
        "Visibility: public fields may appear on an externally published card; internal and restricted fields never leave internal governance use.",
        "When finished, return this workbook to the technical owner so it can be reconciled back into the model's master record.",
    ]
    r = 3
    for line in instructions:
        iws.cell(row=r, column=1, value="•  " + line).alignment = Alignment(wrap_text=True, vertical="top")
        iws.row_dimensions[r].height = 34
        r += 1
    iws.column_dimensions["A"].width = 110

    wb._sheets.sort(key=lambda s: 0 if s.title == "Overview" else (1 if s.title == "Instructions" else 2))

    wb.save(path)
    # Normalize the freshly built workbook via a load/save round-trip so downstream tools
    # (e.g. LibreOffice headless recalculation) behave reliably against this file.
    from openpyxl import load_workbook
    _wb = load_workbook(path)
    _wb.save(path)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("instance")
    ap.add_argument("--schema", default="model-card.schema.json")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--formats", default="docx,xlsx,md,json")
    args = ap.parse_args()

    schema = load_schema(args.schema)
    instance = load_instance(args.instance)
    formats = [f.strip() for f in args.formats.split(",")]

    stem = get(instance, ["model_identity", "model_id"]) or Path(args.instance).stem
    stem = re.sub(r"[^A-Za-z0-9_.-]", "_", stem)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    if "md" in formats:
        p = out_dir / f"{stem}.card.md"
        p.write_text(render_markdown(schema, instance), encoding="utf-8", newline="\n")
        written.append(p)
    if "json" in formats:
        p = out_dir / f"{stem}.card.json"
        p.write_text(render_json_full(instance), encoding="utf-8", newline="\n")
        written.append(p)
        pp = out_dir / f"{stem}.card.public.json"
        pp.write_text(render_json_public(schema, instance), encoding="utf-8", newline="\n")
        written.append(pp)
    if "docx" in formats:
        p = out_dir / f"{stem}.card.docx"
        render_docx(schema, instance, str(p))
        written.append(p)
    if "xlsx" in formats:
        p = out_dir / f"{stem}.card.xlsx"
        render_xlsx(schema, instance, str(p))
        written.append(p)

    print("Wrote:")
    for p in written:
        print(f"  - {p}")


if __name__ == "__main__":
    main()
