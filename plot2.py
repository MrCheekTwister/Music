from collections import defaultdict
import json
import os
from pathlib import Path
import webbrowser
import numpy as np
import pandas as pd

INPUT_DIR = Path("artists_with_genres_by_country")
OUTPUT_HTML = Path("spotify_genre_geomap.html")

# ==============================================================================
# EDIT ONLY THIS LIST TO CHANGE BOX LIMITS, NAMES, COLORS, OR NUMBER OF BOXES
# Format: (upper_limit, label, hex_color) — keep limits ascending, ending at 1.0
# ==============================================================================
BOXES = [
    (0.85, "Very Low",  "#fae1dd"),
    (0.92, "Low",       "#f4978e"),
    (0.96, "Moderate",  "#d6496b"),
    (0.98, "High",      "#8a2257"),
    (1.00, "Very High", "#3d0e36"),
]

ISO3_TO_NAME = {
    "AFG": "Afghanistan", "ALB": "Albania", "DZA": "Algeria", "AND": "Andorra",
    "AGO": "Angola", "ATG": "Antigua and Barbuda", "ARG": "Argentina", "ARM": "Armenia",
    "AUS": "Australia", "AUT": "Austria", "AZE": "Azerbaijan", "BHS": "Bahamas",
    "BHR": "Bahrain", "BGD": "Bangladesh", "BRB": "Barbados", "BLR": "Belarus",
    "BEL": "Belgium", "BLZ": "Belize", "BEN": "Benin", "BTN": "Bhutan",
    "BOL": "Bolivia", "BIH": "Bosnia and Herzegovina", "BWA": "Botswana", "BRA": "Brazil",
    "BRN": "Brunei", "BGR": "Bulgaria", "BFA": "Burkina Faso", "BDI": "Burundi",
    "CPV": "Cabo Verde", "KHM": "Cambodia", "CMR": "Cameroon", "CAN": "Canada",
    "CAF": "Central African Republic", "TCD": "Chad", "CHL": "Chile", "CHN": "China",
    "COL": "Colombia", "COM": "Comoros", "COG": "Congo", "COD": "DR Congo",
    "CRI": "Costa Rica", "CIV": "Côte d'Ivoire", "HRV": "Croatia", "CUB": "Cuba",
    "CYP": "Cyprus", "CZE": "Czechia", "DNK": "Denmark", "DJI": "Djibouti",
    "DMA": "Dominica", "DOM": "Dominican Republic", "ECU": "Ecuador", "EGY": "Egypt",
    "SLV": "El Salvador", "GNQ": "Equatorial Guinea", "ERI": "Eritrea", "EST": "Estonia",
    "SWZ": "Eswatini", "ETH": "Ethiopia", "FJI": "Fiji", "FIN": "Finland",
    "FRA": "France", "GAB": "Gabon", "GMB": "Gambia", "GEO": "Georgia",
    "DEU": "Germany", "GHA": "Ghana", "GRC": "Greece", "GRD": "Grenada",
    "GTM": "Guatemala", "GIN": "Guinea", "GNB": "Guinea-Bissau", "GUY": "Guyana",
    "HTI": "Haiti", "HND": "Honduras", "HKG": "Hong Kong", "HUN": "Hungary",
    "ISL": "Iceland", "IND": "India", "IDN": "Indonesia", "IRN": "Iran",
    "IRQ": "Iraq", "IRL": "Ireland", "ISR": "Israel", "ITA": "Italy",
    "JAM": "Jamaica", "JPN": "Japan", "JOR": "Jordan", "KAZ": "Kazakhstan",
    "KEN": "Kenya", "KIR": "Kiribati", "PRK": "North Korea", "KOR": "South Korea",
    "KWT": "Kuwait", "KGZ": "Kyrgyzstan", "LAO": "Laos", "LVA": "Latvia",
    "LBN": "Lebanon", "LSO": "Lesotho", "LBR": "Liberia", "LBY": "Libya",
    "LIE": "Liechtenstein", "LTU": "Lithuania", "LUX": "Luxembourg", "MAC": "Macao",
    "MDG": "Madagascar", "MWI": "Malawi", "MYS": "Malaysia", "MDV": "Maldives",
    "MLI": "Mali", "MLT": "Malta", "MRT": "Mauritania", "MUS": "Mauritius",
    "MEX": "Mexico", "FSM": "Micronesia", "MDA": "Moldova", "MCO": "Monaco",
    "MNG": "Mongolia", "MNE": "Montenegro", "MAR": "Morocco", "MOZ": "Mozambique",
    "MMR": "Myanmar", "NAM": "Namibia", "NPL": "Nepal", "NLD": "Netherlands",
    "NZL": "New Zealand", "NIC": "Nicaragua", "NER": "Niger", "NGA": "Nigeria",
    "MKD": "North Macedonia", "NOR": "Norway", "OMN": "Oman", "PAK": "Pakistan",
    "PAN": "Panama", "PNG": "Papua New Guinea", "PRY": "Paraguay", "PER": "Peru",
    "PHL": "Philippines", "POL": "Poland", "PRT": "Portugal", "PRI": "Puerto Rico",
    "QAT": "Qatar", "ROU": "Romania", "RUS": "Russia", "RWA": "Rwanda",
    "KNA": "Saint Kitts and Nevis", "LCA": "Saint Lucia", "VCT": "Saint Vincent and the Grenadines",
    "WSM": "Samoa", "SMR": "San Marino", "SAU": "Saudi Arabia", "SEN": "Senegal",
    "SRB": "Serbia", "SYC": "Seychelles", "SLE": "Sierra Leone", "SGP": "Singapore",
    "SVK": "Slovakia", "SVN": "Slovenia", "SOM": "Somalia", "ZAF": "South Africa",
    "SSD": "South Sudan", "ESP": "Spain", "LKA": "Sri Lanka", "SDN": "Sudan",
    "SUR": "Suriname", "SWE": "Sweden", "CHE": "Switzerland", "SYR": "Syria",
    "TWN": "Taiwan", "TJK": "Tajikistan", "TZA": "Tanzania", "THA": "Thailand",
    "TLS": "Timor-Leste", "TGO": "Togo", "TON": "Tonga", "TTO": "Trinidad and Tobago",
    "TUN": "Tunisia", "TUR": "Turkey", "TKM": "Turkmenistan", "UGA": "Uganda",
    "UKR": "Ukraine", "ARE": "United Arab Emirates", "GBR": "United Kingdom",
    "USA": "United States", "URY": "Uruguay", "UZB": "Uzbekistan", "VEN": "Venezuela",
    "VNM": "Vietnam", "YEM": "Yemen", "ZMB": "Zambia", "ZWE": "Zimbabwe", "XKX": "Kosovo",
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Spotify Artist Genre Variety by Country</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1a1a1a;
    background: #ffffff;
    display: flex;
    height: 100vh;
    overflow: hidden;
  }
  #map-pane {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
  }
  #header {
    padding: 16px 24px 8px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 16px;
  }
  #header h1 {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }
  #header p {
    font-size: 13px;
    color: #666;
    margin-top: 2px;
  }
  .mode-toggle {
    display: inline-flex;
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 3px;
    gap: 2px;
    flex-shrink: 0;
  }
  .mode-btn {
    padding: 6px 13px;
    font-size: 12.5px;
    font-weight: 600;
    color: #555;
    background: transparent;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    transition: background 0.15s, color 0.15s, box-shadow 0.15s;
  }
  .mode-btn:hover {
    color: #1a1a1a;
  }
  .mode-btn.active {
    background: #ffffff;
    color: #1a1a1a;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
  }
  #map {
    flex: 1;
    width: 100%;
  }
  #sidebar {
    width: 415px;
    border-left: 1px solid #e5e7eb;
    display: flex;
    flex-direction: column;
    background: #fafafa;
  }
  #sidebar-header {
    padding: 18px 20px 14px;
    border-bottom: 1px solid #e5e7eb;
    background: #ffffff;
  }
  .header-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }
  #country-title {
    font-size: 17px;
    font-weight: 600;
  }
  #global-btn {
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    color: #1a1a1a;
    background: #f3f4f6;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.15s, color 0.15s, border-color 0.15s;
  }
  #global-btn:hover {
    background: #e5e7eb;
  }
  #global-btn.active {
    background: #3d0e36;
    color: #ffffff;
    border-color: #3d0e36;
  }
  #country-meta {
    font-size: 12.5px;
    color: #555;
    margin-top: 4px;
    line-height: 1.4;
  }
  #global-tabs {
    display: none;
    margin-top: 10px;
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 7px;
    padding: 2px;
    gap: 2px;
  }
  .gtab-btn {
    flex: 1;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 600;
    color: #555;
    background: transparent;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.15s, color 0.15s, box-shadow 0.15s;
  }
  .gtab-btn:hover {
    color: #1a1a1a;
  }
  .gtab-btn.active {
    background: #ffffff;
    color: #3d0e36;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
  }
  #table-wrap {
    flex: 1;
    overflow-y: auto;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }
  thead th {
    position: sticky;
    top: 0;
    background: #f3f4f6;
    text-align: left;
    padding: 9px 14px;
    font-weight: 600;
    font-size: 11.5px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #555;
    border-bottom: 1px solid #e5e7eb;
  }
  thead th.num, tbody td.num {
    text-align: right;
    font-variant-numeric: tabular-nums;
  }
  tbody td {
    padding: 8px 14px;
    border-bottom: 1px solid #eeeeee;
  }
  tbody tr:hover {
    background: #fdf2f4;
  }
  tbody tr.clickable-row {
    cursor: pointer;
  }
  .rank-col { width: 52px; color: #777; }
  .val-col { width: 96px; font-weight: 500; }
  .sub-tag {
    color: #888;
    font-size: 11.5px;
    margin-left: 4px;
  }
</style>
</head>
<body>
  <div id="map-pane">
    <div id="header">
      <div>
        <h1 id="main-title">Artist Genre Variety by Country (Normal)</h1>
        <p id="main-subtitle">Gini-Simpson diversity index (1 − Σp²; higher = broader genre mix). Click a country to inspect its genre ranking.</p>
      </div>
      <div class="mode-toggle" role="group" aria-label="Weighting mode">
        <button class="mode-btn active" data-mode="normal" type="button">Normal</button>
        <button class="mode-btn" data-mode="weighted" type="button">Weighted</button>
      </div>
    </div>
    <div id="map"></div>
  </div>

  <aside id="sidebar">
    <div id="sidebar-header">
      <div class="header-top">
        <div id="country-title">Select a country</div>
        <button id="global-btn" type="button">Global</button>
      </div>
      <div id="country-meta">Click any shaded country on the map</div>
      <div id="global-tabs" role="group" aria-label="Global leaderboard type">
        <button class="gtab-btn active" data-gtab="variety" type="button">Country Variety</button>
        <button class="gtab-btn" data-gtab="genres" type="button">Top Genres</button>
      </div>
    </div>
    <div id="table-wrap">
      <table>
        <thead id="table-head">
          <tr>
            <th class="rank-col">Rank</th>
            <th>Genre</th>
            <th class="num val-col">Share</th>
          </tr>
        </thead>
        <tbody id="genre-rows"></tbody>
      </table>
    </div>
  </aside>

<script>
  const MODES = __DATA_JSON__;

  let currentMode = "normal";
  let globalTab = "variety";
  let viewState = { type: "country", iso: null };

  const MODE_META = {
    normal: {
      title: "Artist Genre Variety by Country (Normal)",
      subtitle: "Gini-Simpson diversity index over artist counts (1 − Σp²; higher = broader genre mix). Click a country for its genre ranking.",
      colHeader: "Artists %",
      unitSuffix: "artist-count basis",
      globalUnitLabel: "artists",
    },
    weighted: {
      title: "Artist Genre Variety by Country (Follower-Weighted)",
      subtitle: "Gini-Simpson diversity index weighted by followers (1 − Σp²; higher = broader genre mix). Click a country for its genre ranking.",
      colHeader: "Followers %",
      unitSuffix: "follower-weighted basis",
      globalUnitLabel: "followers",
    }
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatCompact(num) {
    if (num >= 1e9) return (num / 1e9).toFixed(2) + "B";
    if (num >= 1e6) return (num / 1e6).toFixed(1) + "M";
    if (num >= 1e3) return (num / 1e3).toFixed(1) + "K";
    return num.toLocaleString();
  }

  function buildTraces(mode) {
    const d = MODES[mode];
    return d.classes.map((cls) => ({
      type: "choropleth",
      name: cls.label,
      locationmode: "ISO-3",
      locations: cls.iso,
      z: cls.variety,
      zmin: 0,
      zmax: 1,
      text: cls.name,
      customdata: cls.customdata,
      colorscale: [[0, cls.color], [1, cls.color]],
      showscale: false,
      showlegend: true,
      marker: { line: { color: "#ffffff", width: 0.65 } },
      hovertemplate:
        "<b>%{text}</b><br>" +
        "Genre Variety: <b>%{z:.3f}</b> (%{customdata[0]} · ~%{customdata[1]} eff. genres)<br>" +
        "Most Popular Genre: <b>%{customdata[2]}</b> (%{customdata[3]}%)<br>" +
        "Tagged Artists: %{customdata[4]}/%{customdata[5]}" +
        "<extra></extra>"
    }));
  }

  const layout = {
    uirevision: "true",
    margin: { t: 10, b: 10, l: 10, r: 10 },
    geo: {
      projection: { type: "natural earth" },
      showframe: false,
      showcoastlines: false,
      showland: true,
      landcolor: "#f1f3f5",
      bgcolor: "rgba(0,0,0,0)"
    },
    legend: {
      title: { text: "<b>Genre Variety (1 − Σp²)</b>", font: { size: 12, color: "#1a1a1a" } },
      x: 0.015,
      y: 0.06,
      xanchor: "left",
      yanchor: "bottom",
      bgcolor: "rgba(255, 255, 255, 0.92)",
      bordercolor: "#e5e7eb",
      borderwidth: 1,
      font: { size: 11.5, color: "#333" },
      itemsizing: "constant",
      tracegroupgap: 2
    },
    paper_bgcolor: "rgba(0,0,0,0)"
  };

  const config = { responsive: true, displayModeBar: false };

  function renderGlobal() {
    viewState = { type: "global", iso: null };
    const d = MODES[currentMode];
    const meta = MODE_META[currentMode];

    document.getElementById("global-btn").classList.add("active");
    const tabsEl = document.getElementById("global-tabs");
    tabsEl.style.display = "flex";
    tabsEl.querySelectorAll(".gtab-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.gtab === globalTab);
    });

    const tbody = document.getElementById("genre-rows");

    if (globalTab === "variety") {
      document.getElementById("country-title").textContent = "Global Genre Variety";
      document.getElementById("country-meta").textContent =
        `${d.iso.length} countries ranked by variety 1 − Σp² (${meta.unitSuffix})`;

      document.getElementById("table-head").innerHTML = `
        <tr>
          <th class="rank-col">Rank</th>
          <th>Country · #1 Genre</th>
          <th class="num val-col">Variety</th>
        </tr>`;

      tbody.innerHTML = d.iso
        .map((iso, idx) =>
          `<tr class="clickable-row" onclick="renderSidebar('${iso}')">
            <td class="rank-col">${idx + 1}</td>
            <td>${escapeHtml(d.name[idx])}<span class="sub-tag">(${escapeHtml(d.top_genre[idx])})</span></td>
            <td class="num val-col">${d.variety[idx].toFixed(3)}</td>
          </tr>`
        )
        .join("");
    } else {
      document.getElementById("country-title").textContent = "Global Top Genres";
      document.getElementById("country-meta").textContent =
        `${d.global_genres.length.toLocaleString()} genres across ${formatCompact(d.global_total)} tagged ${meta.globalUnitLabel}`;

      document.getElementById("table-head").innerHTML = `
        <tr>
          <th class="rank-col">Rank</th>
          <th>Genre</th>
          <th class="num val-col">${meta.colHeader}</th>
        </tr>`;

      tbody.innerHTML = d.global_genres
        .map((g, idx) => {
          const [genreName, pct, rawVal] = g;
          const countLabel = currentMode === "weighted"
            ? `${formatCompact(rawVal)} fol.`
            : `${rawVal.toLocaleString()} art.`;
          return `<tr>
            <td class="rank-col">${idx + 1}</td>
            <td>${escapeHtml(genreName)}<span class="sub-tag">(${countLabel})</span></td>
            <td class="num val-col">${pct.toFixed(2)}%</td>
          </tr>`;
        })
        .join("");
    }

    document.getElementById("table-wrap").scrollTop = 0;
  }

  function renderSidebar(iso) {
    const d = MODES[currentMode];
    const meta = MODE_META[currentMode];
    const entry = d.countries[iso];
    if (!entry) return;

    viewState = { type: "country", iso: iso };
    document.getElementById("global-btn").classList.remove("active");
    document.getElementById("global-tabs").style.display = "none";

    document.getElementById("country-title").textContent = `${entry.name} (${iso})`;
    document.getElementById("country-meta").textContent =
      `Variety: ${entry.variety.toFixed(3)} (${entry.class_name} · ~${entry.eff_genres.toFixed(1)} eff. genres) · #1: ${entry.top_genre} (${entry.top_pct.toFixed(1)}%)`;

    document.getElementById("table-head").innerHTML = `
      <tr>
        <th class="rank-col">Rank</th>
        <th>Genre</th>
        <th class="num val-col">${meta.colHeader}</th>
      </tr>`;

    const tbody = document.getElementById("genre-rows");
    tbody.innerHTML = entry.genres
      .map((g, idx) =>
        `<tr>
          <td class="rank-col">${idx + 1}</td>
          <td>${escapeHtml(g[0])}</td>
          <td class="num val-col">${g[1].toFixed(1)}%</td>
        </tr>`
      )
      .join("");
    document.getElementById("table-wrap").scrollTop = 0;
  }

  function setMode(mode) {
    if (!MODES[mode] || mode === currentMode) return;
    currentMode = mode;

    document.querySelectorAll(".mode-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.mode === mode);
    });

    const meta = MODE_META[mode];
    document.getElementById("main-title").textContent = meta.title;
    document.getElementById("main-subtitle").textContent = meta.subtitle;

    Plotly.react("map", buildTraces(mode), layout, config);

    if (viewState.type === "global") {
      renderGlobal();
    } else if (viewState.iso && MODES[mode].countries[viewState.iso]) {
      renderSidebar(viewState.iso);
    } else if (MODES[mode].iso.length > 0) {
      renderSidebar(MODES[mode].iso[0]);
    }
  }

  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
  });
  document.getElementById("global-btn").addEventListener("click", renderGlobal);
  document.querySelectorAll(".gtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.gtab === globalTab) return;
      globalTab = btn.dataset.gtab;
      renderGlobal();
    });
  });

  Plotly.newPlot("map", buildTraces(currentMode), layout, config).then((gd) => {
    gd.on("plotly_click", (evt) => {
      if (evt.points && evt.points.length > 0) {
        renderSidebar(evt.points[0].location);
      }
    });
    if (MODES[currentMode].iso.length > 0) {
      renderSidebar(MODES[currentMode].iso[0]);
    }
  });
</script>
</body>
</html>
"""


def parse_genres(raw_val) -> list[str]:
    """Split pipe-delimited genres into deduplicated clean tokens."""
    if pd.isna(raw_val):
        return []
    text = str(raw_val).strip()
    if not text or text.lower() == "nan":
        return []
    seen = set()
    out = []
    for part in text.split("|"):
        g = part.strip()
        if g and g.lower() != "nan" and g not in seen:
            seen.add(g)
            out.append(g)
    return out


def compute_gini_simpson(weights: list[int | float]) -> tuple[float, float]:
    """
    Compute Gini-Simpson diversity index V = 1 - sum(p_i^2) in [0, 1)
    and Effective Number of Genres N_eff = 1 / sum(p_i^2).
    """
    total = float(sum(weights))
    if total <= 0.0:
        return 0.0, 1.0
    hhi = sum((w / total) ** 2 for w in weights)
    variety = max(0.0, 1.0 - hhi)
    eff_genres = (1.0 / hhi) if hhi > 0.0 else 1.0
    return variety, eff_genres


def build_mode_payload(
    records: list[dict],
    countries: dict[str, dict],
    global_genres: list[list],
    global_total: int,
) -> dict:
    """Sort countries by variety descending and bucket them using the top-level BOXES config."""
    records.sort(key=lambda r: (r["variety"], r["tagged"]), reverse=True)
    varieties = np.array([r["variety"] for r in records], dtype=float)

    cutoffs = [box[0] for box in BOXES[:-1]]
    class_indices = np.searchsorted(cutoffs, varieties, side="right")

    classes_payload = []
    for c_idx, (hi, class_name, color) in enumerate(BOXES):
        lo = 0.0 if c_idx == 0 else BOXES[c_idx - 1][0]
        label = f"{class_name} ({lo:.2f}–{hi:.2f})"
        c_recs = [r for r, idx in zip(records, class_indices) if idx == c_idx]

        for r in c_recs:
            countries[r["iso"]]["class_name"] = class_name

        classes_payload.append({
            "label": label,
            "color": color,
            "iso": [r["iso"] for r in c_recs],
            "name": [r["name"] for r in c_recs],
            "variety": [round(r["variety"], 4) for r in c_recs],
            "customdata": [
                [
                    class_name,
                    f"{r['eff_genres']:.1f}",
                    r["top_genre"],
                    f"{r['top_pct']:.1f}",
                    r["tagged"],
                    r["total"],
                ]
                for r in c_recs
            ],
        })

    return {
        "iso": [r["iso"] for r in records],
        "name": [r["name"] for r in records],
        "variety": [round(r["variety"], 4) for r in records],
        "top_genre": [r["top_genre"] for r in records],
        "top_pct": [r["top_pct"] for r in records],
        "global_genres": global_genres,
        "global_total": global_total,
        "classes": classes_payload,
        "countries": countries,
    }


def build_genre_geomap(
    input_dir: Path = INPUT_DIR,
    output_html: Path = OUTPUT_HTML,
) -> None:
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Expected CSV folder not found: {input_dir.resolve()}")

    csv_files = sorted(input_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {input_dir.resolve()}")

    normal_records: list[dict] = []
    normal_countries: dict[str, dict] = {}

    weighted_records: list[dict] = []
    weighted_countries: dict[str, dict] = {}

    global_artist_counts: dict[str, int] = defaultdict(int)
    global_follower_sums: dict[str, int] = defaultdict(int)
    global_tagged_artists = 0
    global_tagged_followers = 0
    seen_global_ids: set[str] = set()

    for csv_path in csv_files:
        iso = csv_path.stem.strip()
        df = pd.read_csv(csv_path)
        if df.empty or "genres" not in df.columns:
            continue

        total_artists = len(df)
        ids = df["id"].astype(str).tolist() if "id" in df.columns else [None] * total_artists
        followers = (
            pd.to_numeric(df["followers_total"], errors="coerce")
            .fillna(0)
            .astype("int64")
            .tolist()
            if "followers_total" in df.columns
            else [0] * total_artists
        )

        artist_counts: dict[str, int] = defaultdict(int)
        follower_sums: dict[str, int] = defaultdict(int)
        tagged_artists = 0
        tagged_followers = 0

        for aid, raw_genres, fol in zip(ids, df["genres"], followers):
            g_list = parse_genres(raw_genres)
            if not g_list:
                continue

            fol_int = int(fol)
            tagged_artists += 1
            tagged_followers += fol_int
            for g in g_list:
                artist_counts[g] += 1
                follower_sums[g] += fol_int

            if aid is None or aid not in seen_global_ids:
                if aid is not None:
                    seen_global_ids.add(aid)
                global_tagged_artists += 1
                global_tagged_followers += fol_int
                for g in g_list:
                    global_artist_counts[g] += 1
                    global_follower_sums[g] += fol_int

        if tagged_artists == 0 or not artist_counts:
            continue

        country_name = ISO3_TO_NAME.get(iso, iso)

        # 1. Normal mode (artist count basis)
        normal_ranked = sorted(
            artist_counts.keys(),
            key=lambda g: (-artist_counts[g], -follower_sums[g], g),
        )
        normal_list = [
            [g, round(100.0 * artist_counts[g] / tagged_artists, 2)]
            for g in normal_ranked
        ]
        n_variety, n_eff = compute_gini_simpson([artist_counts[g] for g in normal_ranked])
        top_n_genre, top_n_pct = normal_list[0]

        normal_records.append({
            "iso": iso,
            "name": country_name,
            "variety": n_variety,
            "eff_genres": n_eff,
            "top_genre": top_n_genre,
            "top_pct": top_n_pct,
            "tagged": tagged_artists,
            "total": total_artists,
        })
        normal_countries[iso] = {
            "name": country_name,
            "variety": round(n_variety, 4),
            "eff_genres": round(n_eff, 1),
            "class_name": "",
            "top_genre": top_n_genre,
            "top_pct": top_n_pct,
            "tagged": tagged_artists,
            "total": total_artists,
            "genres": normal_list,
        }

        # 2. Weighted mode (follower count basis)
        denom_followers = tagged_followers if tagged_followers > 0 else 1
        weighted_ranked = sorted(
            follower_sums.keys(),
            key=lambda g: (-follower_sums[g], -artist_counts[g], g),
        )
        weighted_list = [
            [
                g,
                round(
                    100.0 * follower_sums[g] / denom_followers
                    if tagged_followers > 0
                    else 100.0 * artist_counts[g] / tagged_artists,
                    2,
                ),
            ]
            for g in weighted_ranked
        ]
        w_weights = (
            [follower_sums[g] for g in weighted_ranked]
            if tagged_followers > 0
            else [artist_counts[g] for g in weighted_ranked]
        )
        w_variety, w_eff = compute_gini_simpson(w_weights)
        top_w_genre, top_w_pct = weighted_list[0]

        weighted_records.append({
            "iso": iso,
            "name": country_name,
            "variety": w_variety,
            "eff_genres": w_eff,
            "top_genre": top_w_genre,
            "top_pct": top_w_pct,
            "tagged": tagged_artists,
            "total": total_artists,
        })
        weighted_countries[iso] = {
            "name": country_name,
            "variety": round(w_variety, 4),
            "eff_genres": round(w_eff, 1),
            "class_name": "",
            "top_genre": top_w_genre,
            "top_pct": top_w_pct,
            "tagged": tagged_artists,
            "total": total_artists,
            "genres": weighted_list,
        }

    if not normal_records:
        raise ValueError(
            f"Found {len(csv_files)} CSVs in '{input_dir}', but 0 had non-empty 'genres' values."
        )

    # Global top genres (Normal vs. Weighted)
    g_normal_ranked = sorted(
        global_artist_counts.keys(),
        key=lambda g: (-global_artist_counts[g], -global_follower_sums[g], g),
    )
    g_normal_list = [
        [
            g,
            round(100.0 * global_artist_counts[g] / max(1, global_tagged_artists), 2),
            int(global_artist_counts[g]),
        ]
        for g in g_normal_ranked
    ]

    g_weighted_ranked = sorted(
        global_follower_sums.keys(),
        key=lambda g: (-global_follower_sums[g], -global_artist_counts[g], g),
    )
    g_weighted_list = [
        [
            g,
            round(
                100.0 * global_follower_sums[g] / global_tagged_followers
                if global_tagged_followers > 0
                else 100.0 * global_artist_counts[g] / max(1, global_tagged_artists),
                2,
            ),
            int(global_follower_sums[g]),
        ]
        for g in g_weighted_ranked
    ]

    payload = {
        "normal": build_mode_payload(
            normal_records, normal_countries, g_normal_list, global_tagged_artists
        ),
        "weighted": build_mode_payload(
            weighted_records,
            weighted_countries,
            g_weighted_list,
            global_tagged_followers if global_tagged_followers > 0 else global_tagged_artists,
        ),
    }

    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    output_html.write_text(HTML_TEMPLATE.replace("__DATA_JSON__", safe_json), encoding="utf-8")
    resolved = output_html.resolve()
    print(f"Saved {len(BOXES)}-class genre variety geoplot ({len(normal_records)} countries) to {resolved}")

    if hasattr(os, "startfile"):
        os.startfile(resolved)
    else:
        webbrowser.open(resolved.as_uri())


if __name__ == "__main__":
    build_genre_geomap(INPUT_DIR, OUTPUT_HTML)