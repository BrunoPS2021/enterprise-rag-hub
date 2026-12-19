const API_BASE = "";

async function loadMetrics() {
  const statusEl = document.getElementById("metric-status");
  const chunksEl = document.getElementById("metric-chunks");
  try {
    const res = await fetch(`${API_BASE}/metrics`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    statusEl.textContent = `API: ${data.status ?? "online"}`;
    chunksEl.textContent = `Chunks: ${data.chunks_indexed ?? "-"}`;
  } catch (err) {
    statusEl.textContent = `API: erro (${err.message})`;
  }
}

async function askQuestion() {
  const out = document.getElementById("ask-result");
  const question = document.getElementById("ask-question").value.trim();
  const k = Number(document.getElementById("ask-k").value) || 4;
  const rawDistance = Number(document.getElementById("ask-distance").value);
  const max_distance = Number.isFinite(rawDistance) && rawDistance > 0 ? rawDistance : 1.2;

  if (!question) {
    out.textContent = "Digite uma pergunta antes de enviar.";
    return;
  }

  out.textContent = "Consultando...";
  try {
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, k, max_distance }),
    });
    const data = await res.json();
    out.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    out.textContent = `Erro: ${err.message}`;
  }
}

async function runIngest() {
  const out = document.getElementById("ingest-result");
  const reset = document.getElementById("ingest-reset").checked;
  out.textContent = "Processando ingestão...";
  try {
    const res = await fetch(`${API_BASE}/ingest`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reset }),
    });
    const data = await res.json();
    out.textContent = JSON.stringify(data, null, 2);
    loadMetrics();
  } catch (err) {
    out.textContent = `Erro: ${err.message}`;
  }
}

async function generateChart() {
  const labels = document
    .getElementById("chart-labels")
    .value.split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const values = document
    .getElementById("chart-values")
    .value.split(",")
    .map((v) => Number(v.trim()));
  const chart_type = document.getElementById("chart-type").value;
  const primary_color = document.getElementById("chart-color").value.trim() || "#22c55e";
  const font_family = document.getElementById("chart-font").value.trim() || "DejaVu Sans";
  const title = document.getElementById("chart-title").value.trim() || "Gráfico de Dados";
  const output_name = document.getElementById("chart-file").value.trim() || "painel_grafico.png";

  const res = await fetch(`${API_BASE}/visual/chart`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      labels,
      values,
      output_name,
      style: { chart_type, primary_color, font_family, title },
    }),
  });

  if (res.ok) {
    const img = document.getElementById("chart-preview");
    img.src = `${API_BASE}/assets/${encodeURIComponent(output_name)}?t=${Date.now()}`;
    img.style.display = "block";
    document.getElementById("chart-download").style.display = "block";
  } else {
    alert(`Falha ao gerar gráfico: HTTP ${res.status}`);
  }
}

async function generateLogo() {
  const brand_name = document.getElementById("logo-brand").value.trim() || "Nexus Corp";
  const concept = document.getElementById("logo-concept").value.trim() || "minimalista, tecnológico";
  const primary_color = document.getElementById("logo-primary").value.trim() || "#1e293b";
  const secondary_color = document.getElementById("logo-secondary").value.trim() || "#38bdf8";
  const output_name = document.getElementById("logo-file").value.trim() || "painel_logo.png";

  const res = await fetch(`${API_BASE}/visual/logo`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ brand_name, concept, primary_color, secondary_color, output_name }),
  });

  if (res.ok) {
    const img = document.getElementById("logo-preview");
    img.src = `${API_BASE}/assets/${encodeURIComponent(output_name)}?t=${Date.now()}`;
    img.style.display = "block";
    document.getElementById("logo-download").style.display = "block";
  } else {
    alert(`Falha ao gerar logo: HTTP ${res.status}`);
  }
}

async function downloadAsset(inputId) {
  const filename = document.getElementById(inputId).value.trim();
  if (!filename) return;

  const res = await fetch(`${API_BASE}/assets/${encodeURIComponent(filename)}`);
  if (!res.ok) {
    alert(`Arquivo não encontrado em /assets/${filename}`);
    return;
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

loadMetrics();