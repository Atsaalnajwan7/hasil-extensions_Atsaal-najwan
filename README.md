# PhishShield 2-Layer (Vercel + API + Chrome Extension)

Sistem deteksi dan pemblokiran serangan phishing berbasis **Chrome/Edge Extension (Manifest V3)** dengan arsitektur **2-Layer**:
1. **Layer 1 (Naive Bayes):** Dilatih dari dataset `Phishing_Email.csv` untuk menganalisis isi pesan (`body`).
2. **Layer 2 (Gemini LLM):** Menganalisis profil/alamat pengirim, subjek, isi pesan, tautan (URL), dan skor Layer 1.

## Struktur Proyek
- `vercel.json` — Konfigurasi deployment Serverless Python di Vercel.
- `requirements.txt` — Dependensi Python untuk lokal & Vercel.
- `train_nb.py` — Script training Naive Bayes dari `Phishing_Email.csv` (hasil disimpan ke `api/`).
- `api/index.py` — Endpoint Flask API (`GET /api/health` & `POST /api/analyze`).
- `extension/` — Folder ekstensi Chrome/Edge (sudah mendukung penggantian URL Vercel langsung dari popup).

## Langkah Menjalankan & Training Lokal
1. Ekstrak `Phishing_Email.csv` ke folder utama proyek (sejajar dengan `train_nb.py`).
2. Install library & latih model:
   ```bash
   pip install -r requirements.txt
   python train_nb.py
   ```
   Hasilnya `api/model_nb.joblib` dan `api/vectorizer.joblib` akan otomatis terbuat.
3. Salin `.env.example` menjadi `.env`, isi `GEMINI_API_KEY`.
4. Jalankan API lokal (opsional untuk uji coba):
   ```bash
   python api/index.py
   ```

## Cara Deploy API ke Vercel
1. Push seluruh folder proyek (termasuk `api/model_nb.joblib`, `api/vectorizer.joblib`, `api/index.py`, `vercel.json`, `requirements.txt`) ke GitHub.
2. Buka [vercel.com](https://vercel.com) → **Add New Project** → pilih repository tersebut.
3. Di menu **Environment Variables**, tambahkan:
   - `GEMINI_API_KEY` = API key Gemini kamu
   - `GEMINI_MODEL` = `gemini-2.5-flash`
4. Klik **Deploy**. Setelah selesai, salin URL Vercel (contoh: `https://phishshield-2layer.vercel.app`).

## Cara Memasang Extension di Chrome / Edge
1. Buka `chrome://extensions/` → aktifkan **Developer mode**.
2. Klik **Load unpacked** → pilih folder `extension/`.
3. Klik ikon **PhishShield 2-Layer** di toolbar browser.
4. Masukkan URL Vercel kamu di kolom **URL API Backend**, lalu klik **Simpan & Cek Koneksi**.
