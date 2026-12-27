import json
import operator
from pathlib import Path
from typing import Any, Dict, List

OPS = {
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
    "==": operator.eq,
    "!=": operator.ne,
}

RULES_PATH = Path(__file__).resolve().parent.parent / "data" / "rules.json"

SEVERITY_ORDER = [
    "risiko_dropout_tinggi",
    "risiko_dropout_sedang",
    "risiko_dropout_rendah",
    "perlu_review_data",
]


def load_rules(path: Path = RULES_PATH) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_condition(facts: Dict[str, Any], cond: Dict[str, Any]) -> bool:
    fact_name = cond["fact"]
    op_symbol = cond["op"]
    expected = cond["value"]
    if fact_name not in facts or op_symbol not in OPS:
        return False
    return OPS[op_symbol](facts[fact_name], expected)


def combine_cf(cf_old: float, cf_new: float) -> float:
    if cf_old >= 0 and cf_new >= 0:
        return cf_old + cf_new * (1 - cf_old)
    if cf_old < 0 and cf_new < 0:
        return cf_old + cf_new * (1 + cf_old)
    denom = 1 - min(abs(cf_old), abs(cf_new))
    return (cf_old + cf_new) / denom if denom != 0 else 0.0


def evaluate_facts(facts: Dict[str, Any], rules: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    if rules is None:
        rules = load_rules()

    cf_evidence = float(facts.get("cf_evidence", 1.0))
    cf_scores: Dict[str, float] = {}
    triggered_rules: List[Dict[str, Any]] = []
    recommendations: List[str] = []

    for rule in rules:
        if all(check_condition(facts, c) for c in rule["conditions"]):
            conclusion = rule["conclusion"]
            rule_cf = round(float(rule["cf_rule"]) * cf_evidence, 4)

            if conclusion in cf_scores:
                cf_scores[conclusion] = round(combine_cf(cf_scores[conclusion], rule_cf), 4)
            else:
                cf_scores[conclusion] = rule_cf

            triggered_rules.append({
                "rule_id": rule["rule_id"],
                "description": rule["description"],
                "conclusion": conclusion,
                "cf_applied": rule_cf,
                "recommendation": rule["recommendation"],
            })
            if rule["recommendation"] not in recommendations:
                recommendations.append(rule["recommendation"])

    if not cf_scores:
        final_conclusion = "risiko_dropout_rendah"
        final_cf = 0.25
        recommendations.append("Tidak ada aturan risiko kritis yang aktif")
    else:
        final_conclusion = next(
            (label for label in SEVERITY_ORDER if label in cf_scores),
            max(cf_scores, key=cf_scores.get),
        )
        final_cf = cf_scores[final_conclusion]

    label_map = {
        "risiko_dropout_tinggi": "High Risk",
        "risiko_dropout_sedang": "Medium Risk",
        "risiko_dropout_rendah": "Low Risk",
        "perlu_review_data": "Needs Review",
    }

    return {
        "facts": facts,
        "final_conclusion": final_conclusion,
        "risk_label": label_map.get(final_conclusion, final_conclusion),
        "final_cf": round(final_cf, 4),
        "final_percent": round(final_cf * 100, 2),
        "all_scores": cf_scores,
        "triggered_rules": triggered_rules,
        "recommendations": recommendations,
        "predicted_dropout": 1 if final_conclusion == "risiko_dropout_tinggi" else 0,
    }
