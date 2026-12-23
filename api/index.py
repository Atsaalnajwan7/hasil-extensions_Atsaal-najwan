import os
import json
import joblib
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model_nb.joblib")
VEC_PATH = os.path.join(BASE_DIR, "vectorizer.joblib")

# Load Model Layer 1 (Naive Bayes)
if os.path.exists(MODEL_PATH) and os.path.exists(VEC_PATH):
    nb_model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VEC_PATH)
else:
    nb_model = None
    vectorizer = None

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


def analyze_with_llm(sender: str, subject: str, body: str, links: list, nb_prob: float) -> dict:
    if not client:
        return {
            "is_phishing_llm": nb_prob >= 60.0,
            "confidence": round(nb_prob, 1),
            "risk_level": "BERBAHAYA" if nb_prob >= 60.0 else "AMAN",
            "reasons": ["GEMINI_API_KEY belum disetel di Environment Variables Vercel / .env, menggunakan hasil Layer 1 Naive Bayes."],
        }

    prompt = f"""
Kamu adalah analis keamanan siber spesialis deteksi serangan phishing.
Analisis data berikut yang diekstrak dari halaman webmail / situs yang sedang dibuka pengguna:

- Profil/Alamat Pengirim : {sender}
- Subjek / Judul Halaman : {subject}
- Isi Pesan / Konten     : {body[:2500]}
- Daftar Tautan (URL)    : {links[:12]}
- Skor Layer 1 (Naive Bayes pada isi pesan): {nb_prob:.2f}% indikasi phishing

Evaluasi:
1. Apakah alamat/domain pengirim mencurigakan atau melakukan spoofing merek terkenal?
2. Apakah subjek/isi mengandung taktik rekayasa sosial (urgensi palsu, ancaman pemblokiran, hadiah, permintaan OTP/password/PIN)?
3. Apakah ada URL yang tidak cocok dengan identitas pengirim?

Kembalikan HANYA JSON valid dengan format:
{{
  "is_phishing_llm": true atau false,
  "confidence": angka 0-100,
  "risk_level": "AMAN" | "MENCURIGAKAN" | "BERBAHAYA",
  "reasons": ["alasan singkat dan jelas dalam Bahasa Indonesia 1", "alasan 2"]
}}
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )
    return json.loads(response.text)


@app.route("/", methods=["GET"])
def root():
    return jsonify({
        "service": "PhishShield 2-Layer API",
        "status": "running",
        "endpoints": {
            "health": "GET /api/health",
            "analyze": "POST /api/analyze",
        },
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "layer1_loaded": nb_model is not None,
        "layer2_llm_ready": client is not None,
        "model": GEMINI_MODEL,
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    sender = data.get("sender", "Tidak diketahui")
    subject = data.get("subject", "")
    body = data.get("body", "")
    links = data.get("links", [])

    # --- LAYER 1: NAIVE BAYES (fokus ke isi pesan sesuai Phishing_Email.csv) ---
    if nb_model and vectorizer and body.strip():
        vec = vectorizer.transform([body])
        nb_proba = float(nb_model.predict_proba(vec)[0][1] * 100.0)
    else:
        nb_proba = 0.0
    nb_flagged = nb_proba >= 60.0

    # --- LAYER 2: GEMINI LLM ---
    try:
        llm_result = analyze_with_llm(sender, subject, body, links, nb_proba)
    except Exception as e:
        llm_result = {
            "is_phishing_llm": nb_flagged,
            "confidence": round(nb_proba, 1),
            "risk_level": "BERBAHAYA" if nb_flagged else "AMAN",
            "reasons": [f"Fallback ke Layer 1 karena error LLM: {str(e)}"],
        }

    # --- KEPUTUSAN GABUNGAN (2-LAYER FUSION) ---
    final_block = bool(llm_result.get("is_phishing_llm", False)) or (nb_proba >= 80.0)

    return jsonify({
        "block": final_block,
        "sender": sender,
        "subject": subject,
        "layer1_naive_bayes": {
            "phishing_probability": round(nb_proba, 2),
            "flagged": nb_flagged,
        },
        "layer2_llm": llm_result,
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)
