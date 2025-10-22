# app.py
import os
import joblib
import pandas as pd
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import create_engine, text

# load config
try:
    import config as cfg
except ImportError:
    import config_example as cfg

app = Flask(__name__)
app.secret_key = getattr(cfg, "SECRET_KEY", "change-me")

# load pipeline (joblib .pkl)
MODEL_PATH = os.path.join(os.path.dirname(__file__), "pipeline.pkl")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"pipeline.pkl not found. Place it in project root: {MODEL_PATH}")

loaded = joblib.load(MODEL_PATH)

# If training script saved an artifact dict, handle both cases
if isinstance(loaded, dict):
    PIPELINE = loaded.get("pipeline") or loaded.get("model") or loaded.get("best_model")
    MODEL_NAME = loaded.get("model_name", "Saved Pipeline")
else:
    PIPELINE = loaded
    MODEL_NAME = getattr(PIPELINE, "named_steps", {}).get("clf", None)
    if MODEL_NAME is not None:
        MODEL_NAME = type(MODEL_NAME).__name__
    else:
        MODEL_NAME = "Saved Pipeline"

# Database engine
DB_URI = f"mysql+pymysql://{cfg.MYSQL_USER}:{cfg.MYSQL_PASSWORD}@{cfg.MYSQL_HOST}:{cfg.MYSQL_PORT}/{cfg.MYSQL_DB}"
engine = create_engine(DB_URI, pool_pre_ping=True)

# Options for frontend selects/radios
GENDER_OPTIONS = ["Male", "Female"]
SLEEP_OPTIONS = ["7-8 hours", "5-6 hours", "More than 8 hours", "Less than 5 hours"]
DIET_OPTIONS = ["Healthy", "Moderate", "Unhealthy"]
YES_NO = ["Yes", "No"]

def build_input_row(form):
    """
    Build a pandas DataFrame row that matches the features used at training.
    Edit the keys in this function if your pipeline expects different column names.
    """
    row = {
        "Age": int(form.get("age")),
        "Gender": form.get("gender"),
        "Academic Pressure": int(form.get("academic_pressure")),
        "Study Satisfaction": int(form.get("study_satisfaction")),
        "Sleep Duration": form.get("sleep_duration"),
        "Dietary Habits": form.get("dietary_habits"),
        "Study Hours": int(form.get("study_hours")),
        "Financial Stress": int(form.get("financial_stress")),
        "Have you ever had suicidal thoughts ?": form.get("suicidal_thoughts"),
        "Family History of Mental Illness": form.get("family_history")
    }
    return pd.DataFrame([row])

@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        gender_options=GENDER_OPTIONS,
        sleep_options=SLEEP_OPTIONS,
        diet_options=DIET_OPTIONS,
        yes_no=YES_NO
    )

@app.route("/predict", methods=["POST"])
def predict():
    try:
        # Build input row
        row = build_input_row(request.form)

        # Ensure Pipeline is present and has predict
        pred_raw = PIPELINE.predict(row)[0]  # expects raw label like "Yes"/"No" or 1/0
        # normalize label to string
        label = str(pred_raw)

        # Map to nice outputs
        if label.lower() in ("yes", "1", "true", "y"):
            label_text = "Depressed"
            emoji = "😔"
        elif label.lower() in ("no", "0", "false", "n"):
            label_text = "Not Depressed"
            emoji = "🙂"
        else:
            # If pipeline used string labels like 'Yes'/'No' keep them
            label_text = label
            emoji = "😔" if label_text.lower() in ("yes","depressed") else "🙂"

        # Save to DB
        with engine.begin() as con:
            con.execute(
                text("""
                INSERT INTO submissions
                (age, gender, academic_pressure, study_satisfaction, sleep_duration, dietary_habits,
                 study_hours, financial_stress, suicidal_thoughts, family_history, model_used, predicted_label, predicted_emoji)
                VALUES
                (:age, :gender, :ap, :ss, :sleep, :diet, :hours, :fs, :st, :fh, :model, :label, :emoji)
                """),
                {
                    "age": int(request.form.get("age")),
                    "gender": request.form.get("gender"),
                    "ap": int(request.form.get("academic_pressure")),
                    "ss": int(request.form.get("study_satisfaction")),
                    "sleep": request.form.get("sleep_duration"),
                    "diet": request.form.get("dietary_habits"),
                    "hours": int(request.form.get("study_hours")),
                    "fs": int(request.form.get("financial_stress")),
                    "st": request.form.get("suicidal_thoughts"),
                    "fh": request.form.get("family_history"),
                    "model": MODEL_NAME,
                    "label": label_text,
                    "emoji": emoji
                }
            )

        return render_template("result.html", label=label_text, emoji=emoji, model_name=MODEL_NAME)

    except Exception as e:
        # For debugging show error, but in production log instead
        flash(f"Error during prediction: {e}")
        return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
