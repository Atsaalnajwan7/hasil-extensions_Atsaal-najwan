const inputEl = document.getElementById("api-url");
const saveBtn = document.getElementById("save-btn");

function checkHealth(baseUrl) {
  const cleanUrl = baseUrl.replace(/\/$/, "");
  const pill = document.getElementById("status-pill");
  pill.textContent = "Mengecek...";
  pill.className = "pill";

  fetch(`${cleanUrl}/api/health`)
    .then((r) => r.json())
    .then((data) => {
      pill.textContent = "AKTIF";
      pill.classList.add("online");
      document.getElementById("l1-status").textContent = data.layer1_loaded ? "Siap" : "Belum Dilatih";
      document.getElementById("l2-status").textContent = data.layer2_llm_ready ? "Terhubung" : "No API Key";
      document.getElementById("llm-model").textContent = data.model || "-";
    })
    .catch(() => {
      pill.textContent = "OFFLINE";
      pill.classList.add("offline");
      document.getElementById("l1-status").textContent = "-";
      document.getElementById("l2-status").textContent = "-";
      document.getElementById("llm-model").textContent = "-";
    });
}

chrome.storage.sync.get(["apiUrl"], (res) => {
  const currentUrl = res.apiUrl || DEFAULT_API_URL;
  inputEl.value = currentUrl;
  checkHealth(currentUrl);
});

saveBtn.addEventListener("click", () => {
  const newUrl = (inputEl.value.trim() || DEFAULT_API_URL).replace(/\/$/, "");
  chrome.storage.sync.set({ apiUrl: newUrl }, () => {
    checkHealth(newUrl);
  });
});
