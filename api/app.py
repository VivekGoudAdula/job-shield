from flask import Flask, request, jsonify
import joblib
import os
import re
import nltk
from nltk.corpus import stopwords

# Ensure stopwords are available
try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords")

stop_words = set(stopwords.words("english"))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "..", "model", "model.pkl")

# Load only the pipeline
if not os.path.exists(MODEL_PATH):
    print(f"Error: Model not found at {MODEL_PATH}")
    exit(1)

model = joblib.load(MODEL_PATH)

app = Flask(__name__)

def clean_text(text):
    """Preprocessing and language refinement"""
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z ]", "", text)
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return " ".join(words)

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        raw_text = data.get("text", "")

        if not raw_text or len(raw_text.strip()) < 100:
            return jsonify({
                "fraudulent": 0, 
                "scam_probability": 0.05,
                "note": "Text insufficient for deep analysis."
            })

        # CLEAN AND PREDICT
        input_text = clean_text(raw_text)
        prob = model.predict_proba([input_text])[0][1]

        # CALIBRATION:
        # In a balanced 1:1 model, we can use a stricter threshold.
        # Anything above 45% is a strong concern.
        is_scam = 1 if prob > 0.45 else 0

        return jsonify({
            "fraudulent": int(is_scam),
            "scam_probability": float(prob)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)