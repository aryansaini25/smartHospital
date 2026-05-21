import requests
import os
from .models import Alert, Bed

# 🔑 Hugging Face Config
HF_API_URL = "https://router.huggingface.co/hf-inference/models/facebook/bart-large-mnli"
HF_TOKEN = os.getenv("HUGGING_FACE_TOKEN")

print(f"DEBUG: Hugging Face Token Loaded: {bool(HF_TOKEN)}")

def rule_based_check(text):
    """ Fast keyword matching for obvious emergencies """
    keywords = [
        "chest pain", "can't breathe", "breathing problem", 
        "heart attack", "unconscious", "severe bleeding",
        "accident", "stroke", "poison", "choking"
    ]
    text = text.lower()
    for word in keywords:
        if word in text:
            return True
    return False

def detect_emergency_ai(text):
    """ Zero-shot classification via Hugging Face """
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": text,
        "parameters": {
            "candidate_labels": ["emergency", "urgent", "normal medical request"]
        },
        "options": {
            "wait_for_model": True  # Prevents 503 if model is loading
        }
    }

    print(f"--- AI DETECTION START ---")
    print(f"Text: {text}")

    try:
        # Increased timeout for slower network conditions
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=25)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Zero-shot classification usually returns a DICT with 'labels' and 'scores'
            # or a LIST if multiple inputs are provided.
            if isinstance(data, dict):
                labels = data.get("labels", [])
                scores = data.get("scores", [])
                if labels and scores:
                    return {"label": labels[0], "score": scores[0]}
            elif isinstance(data, list) and len(data) > 0:
                item = data[0]
                return {"label": item.get("label"), "score": item.get("score")}
        else:
            print(f"AI Error Body: {response.text}")
        return None
    except Exception as e:
        print(f"AI Detection Exception: {e}")
        return None

def process_symptoms(text):
    """ Hybrid Detection Engine """
    # 1. Rule-based fast detection
    rule_result = rule_based_check(text)
    if rule_result:
        return rule_result

    # 2. AI-based detection
    if HF_TOKEN:
        result = detect_emergency_ai(text)
        if result:
            label = result["label"]
            score = result["score"]
            
            # More sensitive for demo
            if label == "emergency" and score > 0.6:
                return "CRITICAL"
            elif label == "urgent" and score > 0.4:
                return "WARNING"
            elif label == "emergency" and score > 0.3:
                return "WARNING"

    # Fallback to NORMAL
    return "NORMAL"

def auto_assign_bed(patient):
    """ Find a free bed and link it to the patient """
    free_bed = Bed.objects.filter(is_occupied=False).first()
    if free_bed:
        free_bed.is_occupied = True
        free_bed.patient = patient
        free_bed.save()
        return free_bed
    return None
