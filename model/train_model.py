import pandas as pd
import joblib
import re
import os
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.utils import resample
import nltk
from nltk.corpus import stopwords

# Ensure stopwords
try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords")

stop_words = set(stopwords.words("english"))

# ---------- Text Cleaning ----------
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z ]", "", text)
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return " ".join(words)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "dataset", "fake_job_postings.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

# ---------- Load Data ----------
df = pd.read_csv(DATA_PATH)
df["fraudulent"] = df["fraudulent"].map({'f': 0, 't': 1}).astype(int)

# Combine textual columns ONLY
df["combined_text"] = (
    df["title"].fillna("") + " " + 
    df["company_profile"].fillna("") + " " + 
    df["description"].fillna("") + " " + 
    df["requirements"].fillna("")
).apply(clean_text)

# ---------- DATA BALANCING (CRITICAL) ----------
# We need to make sure the model doesn't just learn "length"
df_safe = df[df["fraudulent"] == 0]
df_fake = df[df["fraudulent"] == 1]

# Downsample safe to match fake count precisely
df_safe_balanced = resample(df_safe, replace=False, n_samples=len(df_fake), random_state=42)
df_final = pd.concat([df_safe_balanced, df_fake])

X_train, X_test, y_train, y_test = train_test_split(
    df_final["combined_text"], df_final["fraudulent"], test_size=0.2, random_state=42
)

# ---------- POWER UP PIPELINE ----------
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=8000, ngram_range=(1,2))),
    ("rf", RandomForestClassifier(n_estimators=300, max_depth=50, random_state=42))
])

print("Training balanced model...")
pipeline.fit(X_train, y_train)

# EVALUATE
print(classification_report(y_test, pipeline.predict(X_test)))

# SAVE
joblib.dump(pipeline, MODEL_PATH)
print("Saved specifically balanced model.")