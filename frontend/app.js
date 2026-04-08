const api = (path) => fetch(path).then((r) => {
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
});

let chart;

function fmt(n) {
  if (n == null || Number.isNaN(n)) return "—";
  return typeof n === "number" ? n.toFixed(2) : String(n);
}

async function loadCompanies() {
  const list = await api("/companies");
  const ul = document.getElementById("companies");
  ul.innerHTML = "";
  list.forEach((sym) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.textContent = sym;
    btn.addEventListener("click", () => selectSymbol(sym, btn));
    li.appendChild(btn);
    ul.appendChild(li);
  });
}

async function selectSymbol(sym, btnEl) {
  document.querySelectorAll("#companies button").forEach((b) => b.classList.remove("active"));
  if (btnEl) btnEl.classList.add("active");

  document.getElementById("chart-title").textContent = sym;
  const [rows, sum] = await Promise.all([
    api(`/data/${encodeURIComponent(sym)}?days=30`),
    api(`/summary/${encodeURIComponent(sym)}`),
  ]);

  document.getElementById("summary").innerHTML = `
    52w high: <strong>${fmt(sum.week_52_high)}</strong> ·
    52w low: <strong>${fmt(sum.week_52_low)}</strong> ·
    avg close: <strong>${fmt(sum.average_price)}</strong> ·
    vol 20d: <strong>${fmt(sum.volatility_20d)}</strong> (custom)
  `;

  const labels = rows.map((r) => r.Date);
  const closes = rows.map((r) => r.Close);

  const ctx = document.getElementById("price-chart");
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Close",
          data: closes,
          borderColor: "#3d8bfd",
          backgroundColor: "rgba(61, 139, 253, 0.1)",
          fill: true,
          tension: 0.2,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: "#e7ecf3" } } },
      scales: {
        x: { ticks: { color: "#8b9cb3", maxRotation: 45 } },
        y: { ticks: { color: "#8b9cb3" } },
      },
    },
  });
}

document.getElementById("btn-compare").addEventListener("click", async () => {
  const s1 = document.getElementById("c1").value.trim();
  const s2 = document.getElementById("c2").value.trim();
  const out = document.getElementById("compare-out");
  if (!s1 || !s2) {
    out.textContent = "Enter both symbols.";
    return;
  }
  try {
    const q = new URLSearchParams({ symbol1: s1, symbol2: s2 });
    const data = await api(`/compare?${q}`);
    out.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    out.textContent = String(e.message || e);
  }
});

loadCompanies().catch((e) => {
  document.getElementById("companies").innerHTML =
    `<li style="color:#f88">Could not load /companies — run fetch_data.py and start the server.<br/><small>${e}</small></li>`;
});
