"""
scripts/prepare_patient_histories.py
=====================================
Phase 2 + 3 — Convert MIMIC-IV CSVs into readable patient-history documents.

Usage:
    python scripts/prepare_patient_histories.py --mimic_dir <path> [--out_dir data/mimic/patient_histories] [--max_patients 200]

The script:
    1. Auto-detects available CSV tables (multi-table MIMIC-IV OR single text-summary CSVs).
    2. Generates individual patient history .txt files in --out_dir.
"""

import os
import sys
import argparse
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("ERROR: pandas is not installed.  Run: pip install pandas")
    sys.exit(1)


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Convert MIMIC-IV CSVs → patient history text files.")
    p.add_argument("--mimic_dir", required=True, help="Root directory of the downloaded MIMIC-IV dataset.")
    p.add_argument("--out_dir", default="data/mimic/patient_histories", help="Output directory for patient history .txt files.")
    p.add_argument("--max_patients", type=int, default=200, help="Maximum number of patients to process.")
    return p.parse_args()


# ── Helpers ───────────────────────────────────────────────────────────────────

def find_csv(root: str, *candidate_names: str) -> pd.DataFrame | None:
    """Search recursively for any of the candidate file names and return the first one found."""
    for dirpath, _, files in os.walk(root):
        for fname in files:
            if fname.lower() in [c.lower() for c in candidate_names]:
                fpath = os.path.join(dirpath, fname)
                try:
                    df = pd.read_csv(fpath, low_memory=False)
                    print(f"  Loaded: {os.path.relpath(fpath, root)}  ({len(df)} rows)")
                    return df
                except Exception as exc:
                    print(f"  Warning: could not load {fpath}: {exc}")
    return None


def clean_val(val) -> str:
    """Return a clean string representation; empty string for NaN/None."""
    if pd.isna(val) if not isinstance(val, str) else False:
        return ""
    s = str(val).strip()
    return "" if s.lower() in ("nan", "none", "null", "") else s


def dedup_list(items: list[str]) -> list[str]:
    seen: set = set()
    out = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


# ── Column detection ──────────────────────────────────────────────────────────

SUBJECT_CANDIDATES = ["subject_id", "SUBJECT_ID", "patientid", "patient_id"]
ADMIT_TIME_CANDIDATES = ["admittime", "ADMITTIME", "admit_time", "admission_time"]
DISCHARGE_CANDIDATES = ["dischtime", "DISCHTIME", "discharge_time"]
ICD_CODE_CANDIDATES = ["icd_code", "ICD_CODE", "icd9_code", "ICD9_CODE", "icd10_code"]
ICD_TITLE_CANDIDATES = ["long_title", "LONG_TITLE", "short_title", "SHORT_TITLE", "icd_title"]
PROC_CANDIDATES = ["long_title", "LONG_TITLE", "short_title", "SHORT_TITLE", "label"]
DRUG_CANDIDATES = ["drug", "DRUG", "drug_name", "medication", "label"]
LAB_LABEL_CANDIDATES = ["label", "LABEL", "test_name", "itemid"]
LAB_VAL_CANDIDATES = ["value", "VALUE", "valuenum", "VALUENUM", "result"]


def first_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def get_subject_col(df: pd.DataFrame) -> str | None:
    return first_col(df, SUBJECT_CANDIDATES)


# ── Document builder ──────────────────────────────────────────────────────────

def build_patient_doc(
    subject_id,
    patients_df: pd.DataFrame | None,
    admissions_df: pd.DataFrame | None,
    diagnoses_df: pd.DataFrame | None,
    procedures_df: pd.DataFrame | None,
    prescriptions_df: pd.DataFrame | None,
    labevents_df: pd.DataFrame | None,
) -> str:
    lines: list[str] = []
    lines.append(f"Patient ID: {subject_id}")
    lines.append("")

    # ── Demographics ─────────────────────────────────────────────────────────
    if patients_df is not None:
        sc = get_subject_col(patients_df)
        if sc:
            row = patients_df[patients_df[sc].astype(str) == str(subject_id)]
            if not row.empty:
                lines.append("Demographics:")
                for col in ["gender", "GENDER", "anchor_age", "anchor_year"]:
                    if col in row.columns:
                        val = clean_val(row.iloc[0][col])
                        if val:
                            lines.append(f"  {col.replace('_', ' ').title()}: {val}")
                lines.append("")

    # ── Admission History ─────────────────────────────────────────────────────
    if admissions_df is not None:
        sc = get_subject_col(admissions_df)
        if sc:
            adm = admissions_df[admissions_df[sc].astype(str) == str(subject_id)]
            if not adm.empty:
                lines.append("Admission History:")
                for _, r in adm.iterrows():
                    admit_col = first_col(adm, ADMIT_TIME_CANDIDATES)
                    disch_col = first_col(adm, DISCHARGE_CANDIDATES)
                    admit_t = clean_val(r[admit_col]) if admit_col else ""
                    disch_t = clean_val(r[disch_col]) if disch_col else ""
                    entry = f"  Admission"
                    if admit_t:
                        entry += f" {admit_t}"
                    if disch_t:
                        entry += f" → Discharge {disch_t}"
                    for extra in ["admission_type", "ADMISSION_TYPE", "admission_location", "discharge_location", "insurance"]:
                        if extra in r.index:
                            val = clean_val(r[extra])
                            if val:
                                entry += f" | {extra.replace('_', ' ').title()}: {val}"
                    lines.append(entry)
                lines.append("")

    # ── Diagnoses ─────────────────────────────────────────────────────────────
    if diagnoses_df is not None:
        sc = get_subject_col(diagnoses_df)
        if sc:
            diag = diagnoses_df[diagnoses_df[sc].astype(str) == str(subject_id)]
            if not diag.empty:
                lines.append("Diagnoses:")
                title_col = first_col(diag, ICD_TITLE_CANDIDATES)
                code_col = first_col(diag, ICD_CODE_CANDIDATES)
                diag_entries = []
                for _, r in diag.iterrows():
                    title = clean_val(r[title_col]) if title_col else ""
                    code = clean_val(r[code_col]) if code_col else ""
                    if title:
                        diag_entries.append(f"  - {title}" + (f" (ICD: {code})" if code else ""))
                    elif code:
                        diag_entries.append(f"  - ICD: {code}")
                for entry in dedup_list(diag_entries):
                    lines.append(entry)
                lines.append("")

    # ── Procedures ────────────────────────────────────────────────────────────
    if procedures_df is not None:
        sc = get_subject_col(procedures_df)
        if sc:
            proc = procedures_df[procedures_df[sc].astype(str) == str(subject_id)]
            if not proc.empty:
                lines.append("Procedures:")
                label_col = first_col(proc, PROC_CANDIDATES)
                proc_entries = []
                for _, r in proc.iterrows():
                    label = clean_val(r[label_col]) if label_col else ""
                    if label:
                        proc_entries.append(f"  - {label}")
                for entry in dedup_list(proc_entries):
                    lines.append(entry)
                lines.append("")

    # ── Medications ───────────────────────────────────────────────────────────
    if prescriptions_df is not None:
        sc = get_subject_col(prescriptions_df)
        if sc:
            rx = prescriptions_df[prescriptions_df[sc].astype(str) == str(subject_id)]
            if not rx.empty:
                lines.append("Medications:")
                drug_col = first_col(rx, DRUG_CANDIDATES)
                rx_entries = []
                for _, r in rx.iterrows():
                    drug = clean_val(r[drug_col]) if drug_col else ""
                    dose_col = first_col(rx, ["dose_val_rx", "DOSE_VAL_RX", "dose", "prod_strength"])
                    dose = clean_val(r[dose_col]) if dose_col and dose_col in r.index else ""
                    entry = f"  - {drug}" if drug else ""
                    if entry and dose:
                        entry += f" ({dose})"
                    if entry:
                        rx_entries.append(entry)
                for entry in dedup_list(rx_entries):
                    lines.append(entry)
                lines.append("")

    # ── Laboratory Findings ───────────────────────────────────────────────────
    if labevents_df is not None:
        sc = get_subject_col(labevents_df)
        if sc:
            lab = labevents_df[labevents_df[sc].astype(str) == str(subject_id)]
            if not lab.empty:
                lines.append("Laboratory Findings:")
                label_col = first_col(lab, LAB_LABEL_CANDIDATES)
                val_col = first_col(lab, LAB_VAL_CANDIDATES)
                lab_entries = []
                for _, r in lab.iterrows():
                    label = clean_val(r[label_col]) if label_col else ""
                    val = clean_val(r[val_col]) if val_col else ""
                    if label:
                        entry = f"  - {label}"
                        if val:
                            unit_col = first_col(lab, ["valueuom", "VALUEUOM", "unit"])
                            unit = clean_val(r[unit_col]) if unit_col and unit_col in r.index else ""
                            entry += f": {val}"
                            if unit:
                                entry += f" {unit}"
                        lab_entries.append(entry)
                for entry in dedup_list(lab_entries[:30]):  # cap lab entries per patient
                    lines.append(entry)
                lines.append("")

    return "\n".join(lines)


# ── Single text-based CSV fallback ────────────────────────────────────────────

def process_text_csv(csv_path: str, out_dir: Path, max_patients: int) -> int:
    """Process single-file text dataset containing columns like 'text', 'summary'."""
    df = pd.read_csv(csv_path, low_memory=False)
    print(f"  Loaded single text dataset: {Path(csv_path).name} ({len(df)} rows)")
    
    text_col = first_col(df, ["text", "TEXT", "summary", "SUMMARY", "clinical_text", "report"])
    if not text_col:
        text_col = df.columns[0]
    
    summary_col = first_col(df, ["summary", "SUMMARY"]) if text_col.lower() != "summary" else None
    id_col = get_subject_col(df)

    written = 0
    limit = min(len(df), max_patients)

    for i in range(limit):
        row = df.iloc[i]
        pid = clean_val(row[id_col]) if id_col else str(i + 1)
        txt = clean_val(row[text_col])
        summ = clean_val(row[summary_col]) if summary_col else ""

        doc_lines = [
            f"Patient ID: {pid}",
            "",
            "Clinical History & Examination:",
            txt
        ]
        if summ:
            doc_lines.extend(["", "Summary / Impression:", summ])
        
        doc = "\n".join(doc_lines)
        out_path = out_dir / f"patient_{str(pid).zfill(6)}.txt"
        out_path.write_text(doc, encoding="utf-8")
        written += 1

    return written


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()
    mimic_root = args.mimic_dir
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nLoading MIMIC-IV tables from: {mimic_root}\n")

    patients_df      = find_csv(mimic_root, "patients.csv", "PATIENTS.csv")
    admissions_df    = find_csv(mimic_root, "admissions.csv", "ADMISSIONS.csv")
    diagnoses_df     = find_csv(mimic_root, "diagnoses_icd.csv", "DIAGNOSES_ICD.csv", "diagnoses.csv")
    procedures_df    = find_csv(mimic_root, "procedures_icd.csv", "PROCEDURES_ICD.csv", "procedures.csv")
    prescriptions_df = find_csv(mimic_root, "prescriptions.csv", "PRESCRIPTIONS.csv")
    labevents_df     = find_csv(mimic_root, "labevents.csv", "LABEVENTS.csv")

    # ── Collect patient IDs ────────────────────────────────────────────────────
    patient_ids: list = []
    for df in [patients_df, admissions_df, diagnoses_df]:
        if df is not None:
            sc = get_subject_col(df)
            if sc:
                patient_ids = sorted(df[sc].dropna().unique().tolist())
                break

    if not patient_ids:
        # Fallback: check if any single CSV with 'text' or 'summary' exists
        csv_files = []
        for dirpath, _, filenames in os.walk(mimic_root):
            for fname in filenames:
                if fname.lower().endswith(".csv"):
                    csv_files.append(os.path.join(dirpath, fname))
        
        if csv_files:
            print("No multi-table relational patient CSVs found. Falling back to text dataset parser...")
            written = process_text_csv(csv_files[0], out_dir, args.max_patients)
            print(f"\nWrote {written} patient history files to: {out_dir}")
            print("Done.")
            return

        print("ERROR: Could not determine patient IDs or find text dataset. Please check the dataset structure.")
        sys.exit(1)

    print(f"\nTotal patients found: {len(patient_ids)}")
    patient_ids = patient_ids[:args.max_patients]
    print(f"Processing first {len(patient_ids)} patients...\n")

    # ── Merge ICD description if available ────────────────────────────────────
    icd_map: dict = {}
    d_icd = find_csv(mimic_root, "d_icd_diagnoses.csv", "D_ICD_DIAGNOSES.csv")
    if d_icd is not None:
        code_col = first_col(d_icd, ["icd_code", "ICD_CODE", "icd9_code"])
        title_col = first_col(d_icd, ["long_title", "LONG_TITLE", "short_title"])
        if code_col and title_col:
            for _, r in d_icd.iterrows():
                icd_map[str(r[code_col])] = str(r[title_col])

    # Enrich diagnoses with descriptions if present
    if diagnoses_df is not None and icd_map:
        code_col = first_col(diagnoses_df, ["icd_code", "ICD_CODE", "icd9_code"])
        if code_col:
            diagnoses_df["long_title"] = diagnoses_df[code_col].astype(str).map(icd_map).fillna("")

    # ── Write patient history files ────────────────────────────────────────────
    written = 0
    for pid in patient_ids:
        doc = build_patient_doc(
            subject_id=pid,
            patients_df=patients_df,
            admissions_df=admissions_df,
            diagnoses_df=diagnoses_df,
            procedures_df=procedures_df,
            prescriptions_df=prescriptions_df,
            labevents_df=labevents_df,
        )
        out_path = out_dir / f"patient_{str(pid).zfill(6)}.txt"
        out_path.write_text(doc, encoding="utf-8")
        written += 1

    print(f"\nWrote {written} patient history files to: {out_dir}")
    print("Done.")


if __name__ == "__main__":
    main()
