let lastSignature = "";

function getApiUrl() {
  return new Promise((resolve) => {
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.sync) {
      chrome.storage.sync.get(["apiUrl"], (res) => {
        resolve((res.apiUrl || DEFAULT_API_URL).replace(/\/$/, ""));
      });
    } else {
      resolve(DEFAULT_API_URL.replace(/\/$/, ""));
    }
  });
}

function extractContext() {
  let sender = "";
  let subject = "";
  let body = "";

  const gmailSender = document.querySelector("span[email]");
  const gmailSubject = document.querySelector("h2.hP");
  const gmailBody = document.querySelector("div.a3s.aiL");

  if (gmailSender || gmailBody) {
    sender = gmailSender
      ? `${gmailSender.innerText} <${gmailSender.getAttribute("email")}>`
      : "Unknown Sender";
    subject = gmailSubject ? gmailSubject.innerText : document.title;
    body = gmailBody ? gmailBody.innerText : "";
  } else {
    sender = window.location.hostname;
    subject = document.title;
    body = document.body ? document.body.innerText.slice(0, 3000) : "";
  }

  const links = Array.from(document.querySelectorAll("a[href]"))
    .map((a) => `${a.innerText.trim()} -> ${a.href}`)
    .filter((item) => item.includes("http"))
    .slice(0, 15);

  return { sender, subject, body, links };
}

function showBlockingOverlay(result) {
  if (document.getElementById("phishshield-overlay")) return;

  const nbScore = result.layer1_naive_bayes.phishing_probability;
  const llm = result.layer2_llm;
  const reasonsHtml = (llm.reasons || [])
    .map((r) => `<li>${r}</li>`)
    .join("");

  const overlay = document.createElement("div");
  overlay.id = "phishshield-overlay";
  overlay.innerHTML = `
    <div class="ps-card">
      <div class="ps-badge">PhishShield 2-Layer Protection</div>
      <h1 class="ps-title">Serangan Phishing Terdeteksi & Diblokir</h1>
      <p class="ps-subtitle">
        Konten dari <strong>${result.sender}</strong> dengan subjek
        <em>"${result.subject || "Tanpa Subjek"}"</em> terindikasi kuat sebagai upaya pencurian data.
      </p>

      <div class="ps-metrics">
        <div class="ps-metric-box">
          <div class="ps-metric-label">Layer 1 · Naive Bayes</div>
          <div class="ps-metric-value">${nbScore}%</div>
        </div>
        <div class="ps-metric-box">
          <div class="ps-metric-label">Layer 2 · Analisis LLM</div>
          <div class="ps-metric-value">${llm.risk_level} (${llm.confidence}%)</div>
        </div>
      </div>

      <div class="ps-detail-box">
        <strong>Alasan Pemblokiran:</strong>
        <ul>${reasonsHtml}</ul>
      </div>

      <div class="ps-actions">
        <button class="ps-btn-safe" id="ps-btn-back">Kembali ke Halaman Aman</button>
        <button class="ps-btn-ignore" id="ps-btn-ignore">Abaikan Risiko</button>
      </div>
    </div>
  `;

  document.body.appendChild(overlay);

  document.getElementById("ps-btn-back").onclick = () => {
    window.history.back();
    overlay.remove();
  };
  document.getElementById("ps-btn-ignore").onclick = () => {
    overlay.remove();
  };
}

async function scanPage() {
  const ctx = extractContext();
  if (!ctx.body || ctx.body.trim().length < 30) return;

  const signature = `${ctx.sender}|${ctx.subject}|${ctx.body.slice(0, 120)}`;
  if (signature === lastSignature) return;
  lastSignature = signature;

  try {
    const apiUrl = await getApiUrl();
    const res = await fetch(`${apiUrl}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ctx),
    });
    const data = await res.json();
    if (data.block) {
      showBlockingOverlay(data);
    }
  } catch (err) {
    console.warn("[PhishShield] API tidak terhubung:", err);
  }
}

const observer = new MutationObserver(() => {
  clearTimeout(window.__psTimer);
  window.__psTimer = setTimeout(scanPage, 1500);
});

observer.observe(document.body, { childList: true, subtree: true });
setTimeout(scanPage, 1500);
