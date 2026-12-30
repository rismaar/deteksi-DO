import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.inference import evaluate_facts, load_rules
from engine.preprocessor import normalize_csv_row

CSV_PATH = ROOT / "students_dropout.csv"
RULES_PATH = ROOT / "data" / "rules.json"
MAX_CF_CAP = 0.99  
NEUTRAL_CF = 0.50  


def shortliffe_buchanan_cf(p_h_given_e: float, p_h: float) -> float:
    if p_h_given_e >= p_h:
        denom = 1.0 - p_h
        return (p_h_given_e - p_h) / denom if denom > 0 else 0.0
    return (p_h_given_e - p_h) / p_h if p_h > 0 else 0.0


def compute_calibration(csv_path: Path = CSV_PATH, rules_path: Path = RULES_PATH) -> List[Dict]:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    rules = load_rules(rules_path)
    stats = {
        r["rule_id"]: {"rule": r, "total": 0, "do": 0, "en": 0, "gr": 0}
        for r in rules
    }

    for row in rows:
        facts = normalize_csv_row(row)
        res = evaluate_facts(facts, rules)
        target = row["Target"].strip()
        for tr in res["triggered_rules"]:
            s = stats[tr["rule_id"]]
            s["total"] += 1
            if target == "Dropout":
                s["do"] += 1
            elif target == "Enrolled":
                s["en"] += 1
            elif target == "Graduate":
                s["gr"] += 1

    n_all = len(rows)
    n_do = sum(1 for r in rows if r["Target"].strip() == "Dropout")
    n_gr = sum(1 for r in rows if r["Target"].strip() == "Graduate")
    p_do_all = n_do / n_all
    p_do_res = n_do / (n_do + n_gr)
    p_gr_res = n_gr / (n_do + n_gr)

    results = []
    for rule in rules:
        rid = rule["rule_id"]
        s = stats[rid]
        conc = rule["conclusion"]
        tot = s["total"]
        d, e, g = s["do"], s["en"], s["gr"]
        res_tot = d + g

        if conc in ("risiko_dropout_tinggi", "risiko_dropout_sedang"):
            p_all = d / tot if tot else 0.0
            lap_all = (d + 1) / (tot + 2)
            p_res = d / res_tot if res_tot else 0.0
            sb_all = shortliffe_buchanan_cf(p_all, p_do_all)
            sb_res = shortliffe_buchanan_cf(p_res, p_do_res)
            new_cf = round(min(max(sb_res, 0.05), MAX_CF_CAP), 2)
        elif conc == "risiko_dropout_rendah":
            p_all = (g + e) / tot if tot else 0.0
            lap_all = (g + e + 1) / (tot + 2)
            p_res = g / res_tot if res_tot else 0.0
            sb_all = shortliffe_buchanan_cf(p_all, 1.0 - p_do_all)
            sb_res = shortliffe_buchanan_cf(p_res, p_gr_res)
            new_cf = round(min(max(sb_res, 0.05), MAX_CF_CAP), 2)
        else:
            lap_all = NEUTRAL_CF
            sb_all = NEUTRAL_CF
            sb_res = NEUTRAL_CF
            new_cf = NEUTRAL_CF

        results.append({
            "rule_id": rid,
            "conclusion": conc,
            "old_cf": rule["cf_rule"],
            "n_total": tot,
            "do": d,
            "en": e,
            "gr": g,
            "lap_all": round(lap_all, 3),
            "sb_all": round(sb_all, 3),
            "sb_res": round(sb_res, 3),
            "new_cf": new_cf,
        })

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Kalibrasi data-driven cf_rule (Shortliffe & Buchanan).")
    parser.add_argument("--apply", action="store_true", help="Tulis nilai new_cf (SB_Res) ke data/rules.json.")
    args = parser.parse_args()

    results = compute_calibration()
    print(f"{'Rule':4s} {'Kesimpulan':22s} {'n':>5s} {'DO':>4s} {'EN':>4s} {'GR':>4s} | {'Lama':>5s} {'LapAll':>6s} {'SB_All':>6s} {'SB_Res':>6s} | {'Baru':>5s}")
    print("-" * 92)
    for r in results:
        print(
            f"{r['rule_id']:4s} {r['conclusion']:22s} {r['n_total']:5d} {r['do']:4d} {r['en']:4d} {r['gr']:4d} | "
            f"{r['old_cf']:5.2f} {r['lap_all']:6.3f} {r['sb_all']:6.3f} {r['sb_res']:6.3f} | {r['new_cf']:5.2f}"
        )

    if args.apply:
        rules = load_rules(RULES_PATH)
        cf_map = {r["rule_id"]: r["new_cf"] for r in results}
        for rule in rules:
            rule["cf_rule"] = cf_map[rule["rule_id"]]
        with open(RULES_PATH, "w", encoding="utf-8") as f:
            json.dump(rules, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"\n[OK] Bobot cf_rule (SB_Res, cap={MAX_CF_CAP}) berhasil diterapkan ke {RULES_PATH}")
    else:
        print("\n[INFO] Mode pratinjau. Tambahkan --apply untuk memperbarui data/rules.json.")


if __name__ == "__main__":
    main()
