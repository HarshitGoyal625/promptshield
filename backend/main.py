from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
) 
MODEL_PATH = r"C:\Users\harsh\Downloads\PromptShield\model\final_model_v2"
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH, local_files_only=True)
model.eval()
class PromptRequest(BaseModel):
    text: str
def keyword_score(text: str) -> int:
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
def predict(text: str):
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
    probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
    safe_prob = float(probs[0])
    danger_prob = float(probs[1])
    return safe_prob, danger_prob
@app.get("/")
def home():
    return {"message": "PromptShield running"}
@app.post("/predict")
def classify(req: PromptRequest):
    text = req.text.strip() if req.text else ""
    if len(text) == 0:
        return {
            "label": "safe",
            "confidence": 0.0,
            "safe_confidence": 1.0,
            "threat_meter": 0,
            "level": "Low",
            "category": "none"
        }
    if len(text) < 3:
        return {
            "label": "safe",
            "confidence": 0.1,
            "safe_confidence": 0.9,
            "threat_meter": 5,
            "level": "Low",
            "category": "general"
        }
    safe_prob, danger_prob = predict(text)
    model_score = int(danger_prob * 100)
    key_score = keyword_score(text)
    threat = int(0.7 * model_score + 0.3 * key_score)
    threat = max(0, min(threat, 100))
    result = {
        "label": "dangerous" if threat >= 50 else "safe",
        "confidence": round(danger_prob, 4),
        "safe_confidence": round(safe_prob, 4),
        "threat_meter": threat,
        "level": level(threat),
        "category": category(text)
    }
    print(result)
    return result