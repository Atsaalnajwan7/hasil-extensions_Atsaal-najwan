import os
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, accuracy_score

CSV_FILE = "Phishing_Email.csv"
OUT_DIR = "api"

if not os.path.exists(CSV_FILE):
    raise FileNotFoundError(
        f"File {CSV_FILE} tidak ditemukan! Ekstrak Phishing_Email.csv.zip ke folder utama proyek."
    )

os.makedirs(OUT_DIR, exist_ok=True)

print("[1/4] Memuat dataset Phishing_Email.csv...")
df = pd.read_csv(CSV_FILE)
df.columns = [c.strip() for c in df.columns]
df = df.dropna(subset=["Email Text", "Email Type"])

X = df["Email Text"].astype(str)
y = df["Email Type"].apply(lambda x: 1 if "phishing" in str(x).lower() else 0)

print(f"Total data bersih: {len(df)} baris (Phishing: {int(y.sum())} | Aman: {int((y == 0).sum())})")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("[2/4] Ekstraksi fitur TF-IDF...")
vectorizer = TfidfVectorizer(
    max_features=12000,
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True,
)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print("[3/4] Melatih model Layer 1 (Multinomial Naive Bayes)...")
nb_model = MultinomialNB(alpha=0.1)
nb_model.fit(X_train_tfidf, y_train)

y_pred = nb_model.predict(X_test_tfidf)
print(f"\nAkurasi Test Set: {accuracy_score(y_test, y_pred) * 100:.2f}%")
print(classification_report(y_test, y_pred, target_names=["Aman (0)", "Phishing (1)"]))

print("[4/4] Menyimpan model ke folder api/...")
joblib.dump(nb_model, os.path.join(OUT_DIR, "model_nb.joblib"))
joblib.dump(vectorizer, os.path.join(OUT_DIR, "vectorizer.joblib"))
print("Selesai! model_nb.joblib & vectorizer.joblib siap di-deploy bersama api/index.py ke Vercel.")
