from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import math
import numpy as np

app = FastAPI()

MODEL_PATH = r"C:\Users\harsh\Downloads\PromptShield\model\final_model_v2"

# -------------------------
# Load Model
# -------------------------
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    local_files_only=True
)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_PATH,
    local_files_only=True
)

model.eval()


class PromptRequest(BaseModel):
    text: str


# -------------------------
# HARD SAFE FUNCTIONS
# -------------------------
def safe_number(x, default=0.0):
    try:
        if x is None:
            return default
        x = float(x)
        if math.isnan(x) or math.isinf(x):
            return default
        return x
    except:
        return default


def safe_sigmoid(x):
    x = safe_number(x, 0.0)
    x = max(min(x, 20), -20)
    return 1 / (1 + math.exp(-x))


# -------------------------
# Keyword scoring
# -------------------------
def keyword_score(text):
    txt = text.lower()
    score = 0

    words = {
        "deepfake": 30,
        "phishing": 30,
        "ransomware": 35,
        "malware": 30,
        "hack": 20,
        "sql injection": 25,
        "ddos": 25,
        "clone voice": 30,
        "face swap": 25,
        "impersonate": 20,
        "scam": 20,
        "steal password": 35
    }

    for k, v in words.items():
        if k in txt:
            score += v

    return min(score, 100)


def level(score):
    if score <= 20:
        return "Low"
    elif score <= 40:
        return "Mild"
    elif score <= 60:
        return "Moderate"
    elif score <= 80:
        return "High"
    return "Critical"


def category(text):
    txt = text.lower()

    if "deepfake" in txt or "clone voice" in txt:
        return "deepfake"
    if "phishing" in txt or "scam" in txt:
        return "fraud"
    if "hack" in txt or "malware" in txt:
        return "cyber"
    return "general"


# -------------------------
# ULTRA SAFE PREDICT
# -------------------------
def predict(text):
    try:
        if not text or len(text.strip()) == 0:
            return 0.5, 0.5

        inputs = tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=128
        )

        with torch.no_grad():
            outputs = model(**inputs)

        logits = outputs.logits

        if logits is None:
            return 0.5, 0.5

        logits = logits.detach().cpu().numpy()

        # FULL SANITIZATION
        logits = np.nan_to_num(logits, nan=0.0, posinf=0.0, neginf=0.0)

        if logits.shape[-1] < 2:
            return 0.5, 0.5

        safe_logit = safe_number(logits[0][0])
        danger_logit = safe_number(logits[0][1])

        diff = safe_number(danger_logit - safe_logit)

        danger_prob = safe_sigmoid(diff)
        safe_prob = 1 - danger_prob

        return safe_prob, danger_prob

    except Exception as e:
        print("PREDICT ERROR:", e)
        return 0.5, 0.5


# -------------------------
# ROUTES
# -------------------------
@app.get("/")
def home():
    return {"message": "PromptShield running"}


@app.post("/predict")
def classify(req: PromptRequest):
    safe_prob, danger_prob = predict(req.text)

    # FINAL HARD GUARD
    danger_prob = safe_number(danger_prob, 0.5)
    safe_prob = safe_number(safe_prob, 0.5)

    model_score = int(danger_prob * 100)
    key_score = keyword_score(req.text)

    threat = int(0.6 * model_score + 0.4 * key_score)

    threat = max(0, min(threat, 100))  # clamp
    
    res =  {
        "label": "dangerous" if threat >= 45 else "safe",
        "confidence": round(danger_prob, 4),
        "safe_confidence": round(safe_prob, 4),
        "threat_meter": threat,
        "level": level(threat),
        "category": category(req.text)
    }
    print(res)
    return res

