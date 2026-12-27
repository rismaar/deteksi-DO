import math
from typing import Any, Dict, Iterable, List

CSV_REQUIRED_ALIASES: Dict[str, List[str]] = {
    "sks_enrolled_sem1": [
        "sks_enrolled_sem1",
        "Curricular units 1st sem (enrolled)",
        "Curricular units 1st semester (enrolled)",
    ],
    "sks_approved_sem1": [
        "sks_approved_sem1",
        "Curricular units 1st sem (approved)",
        "Curricular units 1st semester (approved)",
    ],
    "evaluations_sem1": [
        "evaluations_sem1",
        "Curricular units 1st sem (evaluations)",
        "Curricular units 1st semester (evaluations)",
    ],
    "gpa_sem1": [
        "gpa_sem1",
        "Curricular units 1st sem (grade)",
        "Curricular units 1st semester (grade)",
    ],
    "tuition_up_to_date": [
        "tuition_up_to_date",
        "Tuition fees up to date",
        "Tuition up to date",
    ],
    "debtor": ["debtor", "Debtor"],
    "scholarship_holder": ["scholarship_holder", "Scholarship holder"],
    "age_at_enrollment": ["age_at_enrollment", "Age at enrollment"],
}

CSV_OPTIONAL_ALIASES: Dict[str, List[str]] = {
    "cf_evidence": ["cf_evidence", "Certainty factor of evidence"],
}


def to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    text = str(value).strip().lower()
    if text in {"", "nan", "none", "null", "0", "0.0", "false", "no", "tidak"}:
        return False
    if text in {"1", "1.0", "true", "yes", "ya", "on"}:
        return True
    try:
        num = float(text)
        return not math.isnan(num) and num != 0
    except ValueError:
        return False


def _clean_col_name(name: Any) -> str:
    return str(name).strip().lstrip("\ufeff")


def _get_first(data: Dict[str, Any], keys: Iterable[str], default=None):
    for key in keys:
        if key in data and data[key] not in (None, ""):
            return data[key]
    return default


def validate_csv_columns(columns: Iterable[Any]) -> List[str]:
    clean_cols = {_clean_col_name(col) for col in columns}
    missing: List[str] = []
    for fact_name, aliases in CSV_REQUIRED_ALIASES.items():
        if not any(alias in clean_cols for alias in aliases):
            missing.append(f"{fact_name} ({aliases[1]})")
    return missing


def normalize_single_input(form_data: Dict[str, Any]) -> Dict[str, Any]:
    enrolled = max(float(form_data.get("sks_enrolled_sem1", 0) or 0), 0.0)
    approved = max(float(form_data.get("sks_approved_sem1", 0) or 0), 0.0)
    ratio = round(min(max(approved / enrolled, 0.0), 1.0), 4) if enrolled > 0 else 0.0

    raw_eval = form_data.get("evaluations_sem1")
    if raw_eval in (None, ""):
        evaluations = int(enrolled)
    else:
        evaluations = int(max(float(raw_eval), 0.0))

    raw_gpa = float(form_data.get("gpa_sem1", 0.0) or 0.0)
    gpa_val = round(raw_gpa / 5.0, 2) if raw_gpa > 4.0 else round(max(raw_gpa, 0.0), 2)

    return {
        "sks_enrolled_sem1": int(enrolled),
        "sks_approved_sem1": int(approved),
        "evaluations_sem1": evaluations,
        "sks_pass_ratio_sem1": ratio,
        "gpa_sem1": gpa_val,
        "tuition_up_to_date": to_bool(form_data.get("tuition_up_to_date", 0)),
        "debtor": to_bool(form_data.get("debtor", False)),
        "scholarship_holder": to_bool(form_data.get("scholarship_holder", False)),
        "age_at_enrollment": int(float(form_data.get("age_at_enrollment", 18) or 18)),
        "cf_evidence": float(form_data.get("cf_evidence", 1.0) or 1.0),
    }


def normalize_csv_row(row: Dict[str, Any]) -> Dict[str, Any]:
    clean_row = {_clean_col_name(k): v for k, v in row.items()}

    enrolled = _get_first(clean_row, CSV_REQUIRED_ALIASES["sks_enrolled_sem1"], 0)
    approved = _get_first(clean_row, CSV_REQUIRED_ALIASES["sks_approved_sem1"], 0)
    evaluations = _get_first(clean_row, CSV_REQUIRED_ALIASES["evaluations_sem1"], None)

    enrolled_val = max(float(enrolled), 0.0)
    approved_val = max(float(approved), 0.0)
    ratio = round(min(max(approved_val / enrolled_val, 0.0), 1.0), 4) if enrolled_val > 0 else 0.0
    evaluations_val = int(max(float(evaluations), 0.0)) if evaluations is not None else int(enrolled_val)

    raw_gpa = float(_get_first(clean_row, CSV_REQUIRED_ALIASES["gpa_sem1"], 0.0))
    gpa_val = round(raw_gpa / 5.0, 2) if raw_gpa > 4.0 else round(max(raw_gpa, 0.0), 2)

    return {
        "sks_enrolled_sem1": int(enrolled_val),
        "sks_approved_sem1": int(approved_val),
        "evaluations_sem1": evaluations_val,
        "sks_pass_ratio_sem1": ratio,
        "gpa_sem1": gpa_val,
        "tuition_up_to_date": to_bool(
            _get_first(clean_row, CSV_REQUIRED_ALIASES["tuition_up_to_date"], 0)
        ),
        "debtor": to_bool(_get_first(clean_row, CSV_REQUIRED_ALIASES["debtor"], 0)),
        "scholarship_holder": to_bool(
            _get_first(clean_row, CSV_REQUIRED_ALIASES["scholarship_holder"], 0)
        ),
        "age_at_enrollment": int(
            float(_get_first(clean_row, CSV_REQUIRED_ALIASES["age_at_enrollment"], 18))
        ),
        "cf_evidence": float(_get_first(clean_row, CSV_OPTIONAL_ALIASES["cf_evidence"], 1.0)),
    }
