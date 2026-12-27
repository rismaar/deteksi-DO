import io
import os
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from engine.inference import evaluate_facts, load_rules
from engine.preprocessor import normalize_csv_row, normalize_single_input, validate_csv_columns

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
LAST_BATCH_CSV = None

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    form_values = {
        "sks_enrolled_sem1": 6,
        "sks_approved_sem1": 4,
        "evaluations_sem1": 6,
        "gpa_sem1": 2.4,
        "tuition_up_to_date": "1",
        "debtor": "0",
        "scholarship_holder": "0",
        "age_at_enrollment": 19,
        "cf_evidence": 0.9,
    }

    if request.method == "POST":
        form_values = request.form.to_dict()
        facts = normalize_single_input(form_values)
        result = evaluate_facts(facts)

    return render_template("index.html", result=result, form_values=form_values)


@app.route("/rules")
def rules_page():
    rules = load_rules()
    return render_template("rules.html", rules=rules)


@app.route("/batch", methods=["GET", "POST"])
def batch_page():
    global LAST_BATCH_CSV
    summary = None
    preview_rows = None
    error_msg = None
    uploaded_filename = None

    if request.method == "POST":
        file = request.files.get("csv_file")
        if not file or not file.filename.lower().endswith(".csv"):
            error_msg = "Harap upload file dengan format .csv"
        else:
            uploaded_filename = os.path.basename(file.filename)
            try:
                raw_bytes = file.read()
                try:
                    df = pd.read_csv(io.BytesIO(raw_bytes))
                    if len(df.columns) == 1 and ";" in str(df.columns[0]):
                        df = pd.read_csv(io.BytesIO(raw_bytes), sep=";")
                except Exception:
                    df = pd.read_csv(io.BytesIO(raw_bytes), sep=";")

                missing_cols = validate_csv_columns(df.columns)
                if missing_cols:
                    error_msg = (
                        f"Format kolom CSV ({uploaded_filename}) tidak lengkap. "
                        f"Kolom wajib yang tidak ditemukan: {', '.join(missing_cols)}."
                    )
                elif df.empty:
                    error_msg = f"File CSV ({uploaded_filename}) kosong (tidak memiliki baris data)."
                else:
                    df = df.head(500).copy()
                    rules = load_rules()
                    preds, cf_list, labels = [], [], []
                    for _, row in df.iterrows():
                        facts = normalize_csv_row(row.to_dict())
                        res = evaluate_facts(facts, rules)
                        preds.append(res["predicted_dropout"])
                        cf_list.append(res["final_cf"])
                        labels.append(res["risk_label"])

                    df["pred_dropout"] = preds
                    df["risk_label"] = labels
                    df["cf_score"] = cf_list

                    summary = {
                        "filename": uploaded_filename,
                        "total_rows": len(df),
                        "high_risk": int((df["risk_label"] == "High Risk").sum()),
                        "medium_risk": int((df["risk_label"] == "Medium Risk").sum()),
                        "low_risk": int((df["risk_label"] == "Low Risk").sum()),
                        "needs_review": int((df["risk_label"] == "Needs Review").sum()),
                    }

                    if "Target" in df.columns:
                        y_true = (df["Target"].astype(str).str.strip().str.lower() == "dropout").astype(int)
                        summary["has_metrics"] = True
                    elif "actual_dropout" in df.columns:
                        y_true = df["actual_dropout"].astype(int)
                        summary["has_metrics"] = True
                    else:
                        y_true = None

                    if y_true is not None:
                        summary["precision"] = round(precision_score(y_true, preds, zero_division=0), 3)
                        summary["recall"] = round(recall_score(y_true, preds, zero_division=0), 3)
                        summary["f1"] = round(f1_score(y_true, preds, zero_division=0), 3)
                        summary["cm"] = confusion_matrix(y_true, preds, labels=[0, 1]).tolist()

                    LAST_BATCH_CSV = df.to_csv(index=False).encode("utf-8")
                    preview_rows = df[["risk_label", "cf_score", "pred_dropout"]].head(15).to_dict(orient="records")

            except Exception as exc:
                error_msg = f"Gagal memproses csv: {exc}"

    return render_template(
        "batch.html",
        summary=summary,
        preview_rows=preview_rows,
        error_msg=error_msg,
        uploaded_filename=uploaded_filename,
    )

@app.route("/batch/template")
def batch_template():
    template_df = pd.DataFrame([
        {
            "sks_enrolled_sem1": 18,
            "sks_approved_sem1": 18,
            "evaluations_sem1": 18,
            "gpa_sem1": 3.5,
            "tuition_up_to_date": 1,
            "debtor": 0,
            "scholarship_holder": 0,
            "age_at_enrollment": 19,
            "cf_evidence": 1.0,
        },
        {
            "sks_enrolled_sem1": 18,
            "sks_approved_sem1": 6,
            "evaluations_sem1": 12,
            "gpa_sem1": 1.8,
            "tuition_up_to_date": 0,
            "debtor": 1,
            "scholarship_holder": 0,
            "age_at_enrollment": 25,
            "cf_evidence": 0.9,
        },
    ])
    csv_bytes = template_df.to_csv(index=False).encode("utf-8")
    return send_file(
        io.BytesIO(csv_bytes),
        mimetype="text/csv",
        as_attachment=True,
        download_name="template_deteksi_dropout.csv",
    )

@app.route("/batch/download")
def batch_download():
    if LAST_BATCH_CSV is None:
        return "Belum ada hasil batch untuk diunduh", 404
    return send_file(
        io.BytesIO(LAST_BATCH_CSV),
        mimetype="text/csv",
        as_attachment=True,
        download_name="dropout_eval_result.csv",
    )

@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    payload = request.get_json(silent=True) or {}
    facts = normalize_single_input(payload)
    return jsonify(evaluate_facts(facts))


if __name__ == "__main__":
    app.run(debug=False )