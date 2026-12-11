import json
import math
from pathlib import Path
import webbrowser
import pandas as pd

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
<title>Spotify Top 100 Artists by Country</title>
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
    width: 390px;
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
    background: #1a1a1a;
    color: #ffffff;
    border-color: #1a1a1a;
  }
  #country-meta {
    font-size: 12.5px;
    color: #555;
    margin-top: 4px;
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
    background: #f0f4f8;
  }
  tbody tr.clickable-row {
    cursor: pointer;
  }
  .rank-col { width: 52px; color: #777; }
  .val-col { width: 112px; font-weight: 500; }
</style>
</head>
<body>
  <div id="map-pane">
    <div id="header">
      <div>
        <h1 id="main-title">Top-100 Artist Popularity by Country</h1>
        <p id="main-subtitle">Zero-padded average across top 100 slots (missing slots scored as 0). Click a country to inspect its roster.</p>
      </div>
      <div class="mode-toggle" role="group" aria-label="Metric mode">
        <button class="mode-btn active" data-mode="popularity" type="button">Popularity</button>
        <button class="mode-btn" data-mode="followers" type="button">Followers</button>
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
    </div>
    <div id="table-wrap">
      <table>
        <thead id="table-head">
          <tr>
            <th class="rank-col">Rank</th>
            <th>Name</th>
            <th class="num val-col">Popularity</th>
          </tr>
        </thead>
        <tbody id="artist-rows"></tbody>
      </table>
    </div>
  </aside>

<script>
  const MODES = __DATA_JSON__;

  let currentMode = "popularity";
  let viewState = { type: "country", iso: null };

  const MODE_META = {
    popularity: {
      title: "Top-100 Artist Popularity by Country",
      subtitle: "Zero-padded average across top 100 slots (missing slots scored as 0). Click a country to inspect its roster.",
      colHeader: "Popularity",
      globalColHeader: "Avg Score",
      hoverLabel: "Top-100 Avg Popularity",
      colorbarTitle: "Top-100 Avg",
      formatAvg: (v) => v.toFixed(1),
      formatArtist: (v) => Math.round(v).toString(),
    },
    followers: {
      title: "Top-100 Artist Followers by Country",
      subtitle: "Zero-padded average followers across top 100 slots (log-scaled color). Click a country to inspect its roster.",
      colHeader: "Followers",
      globalColHeader: "Avg Followers",
      hoverLabel: "Top-100 Avg Followers",
      colorbarTitle: "Top-100 Avg",
      formatAvg: (v) => Math.round(v).toLocaleString("en-US"),
      formatArtist: (v) => Math.round(v).toLocaleString("en-US"),
    }
  };

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function buildTrace(mode) {
    const d = MODES[mode];
    const meta = MODE_META[mode];
    const formattedAvgs = d.avg.map(meta.formatAvg);
    const customdata = d.count.map((cnt, i) => [cnt, formattedAvgs[i]]);

    const colorbar = {
      title: { text: meta.colorbarTitle, font: { size: 12 } },
      thickness: 12,
      len: 0.65,
      x: 0.98
    };

    if (mode === "followers") {
      colorbar.tickvals = [3, 4, 5, 6, 7];
      colorbar.ticktext = ["1K", "10K", "100K", "1M", "10M"];
    }

    return {
      type: "choropleth",
      locationmode: "ISO-3",
      locations: d.iso,
      z: d.z,
      text: d.name,
      customdata: customdata,
      colorscale: "YlGnBu",
      reversescale: true,
      marker: { line: { color: "#ffffff", width: 0.6 } },
      colorbar: colorbar,
      hovertemplate:
        "<b>%{text}</b><br>" +
        meta.hoverLabel + ": <b>%{customdata[1]}</b><br>" +
        "Listed Artists: %{customdata[0]}/100" +
        "<extra></extra>"
    };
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
    paper_bgcolor: "rgba(0,0,0,0)"
  };

  const config = { responsive: true, displayModeBar: false };

  function renderGlobal() {
    viewState = { type: "global", iso: null };
    const d = MODES[currentMode];
    const meta = MODE_META[currentMode];

    document.getElementById("global-btn").classList.add("active");
    document.getElementById("country-title").textContent = "Global Ranking";
    document.getElementById("country-meta").textContent =
      `${d.iso.length} countries ranked by penalized Top-100 ${currentMode}`;

    document.getElementById("table-head").innerHTML = `
      <tr>
        <th class="rank-col">Rank</th>
        <th>Country</th>
        <th class="num val-col">${meta.globalColHeader}</th>
      </tr>`;

    const tbody = document.getElementById("artist-rows");
    tbody.innerHTML = d.iso
      .map((iso, idx) =>
        `<tr class="clickable-row" onclick="renderSidebar('${iso}')">
          <td class="rank-col">${idx + 1}</td>
          <td>${escapeHtml(d.name[idx])} <span style="color:#888;font-size:11.5px">(${iso})</span></td>
          <td class="num val-col">${meta.formatAvg(d.avg[idx])}</td>
        </tr>`
      )
      .join("");
    document.getElementById("table-wrap").scrollTop = 0;
  }

  function renderSidebar(iso) {
    const d = MODES[currentMode];
    const meta = MODE_META[currentMode];
    const entry = d.rosters[iso];
    if (!entry) return;

    viewState = { type: "country", iso: iso };
    document.getElementById("global-btn").classList.remove("active");
    document.getElementById("country-title").textContent = `${entry.name} (${iso})`;
    document.getElementById("country-meta").textContent =
      `Penalized Top-100 Avg: ${meta.formatAvg(entry.avg)} · ${entry.count}/100 artists listed`;

    document.getElementById("table-head").innerHTML = `
      <tr>
        <th class="rank-col">Rank</th>
        <th>Name</th>
        <th class="num val-col">${meta.colHeader}</th>
      </tr>`;

    const tbody = document.getElementById("artist-rows");
    tbody.innerHTML = entry.artists
      .map((a, idx) =>
        `<tr>
          <td class="rank-col">${idx + 1}</td>
          <td>${escapeHtml(a[0])}</td>
          <td class="num val-col">${meta.formatArtist(a[1])}</td>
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

    Plotly.react("map", [buildTrace(mode)], layout, config);

    if (viewState.type === "global") {
      renderGlobal();
    } else if (viewState.iso && MODES[mode].rosters[viewState.iso]) {
      renderSidebar(viewState.iso);
    } else if (MODES[mode].iso.length > 0) {
      renderSidebar(MODES[mode].iso[0]);
    }
  }

  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
  });
  document.getElementById("global-btn").addEventListener("click", renderGlobal);

  Plotly.newPlot("map", [buildTrace(currentMode)], layout, config).then((gd) => {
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


def _load_mode_from_folder(
    folder: Path,
    metric_col: str,
    top_n: int = 100,
    log_scale: bool = False,
) -> dict:
    if not folder.is_dir():
        raise FileNotFoundError(f"Expected CSV folder not found: {folder.resolve()}")

    csv_files = sorted(folder.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {folder.resolve()}")

    records = []
    rosters = {}

    for csv_path in csv_files:
        iso = csv_path.stem.strip()
        group = pd.read_csv(csv_path)
        if group.empty:
            continue

        if "rank" in group.columns:
            group = group.sort_values("rank", ascending=True)
        group = group.head(top_n)

        vals = pd.to_numeric(group[metric_col], errors="coerce").fillna(0)
        count = len(group)
        penalized_avg = float(vals.sum()) / top_n
        z_val = (
            math.log10(penalized_avg + 1.0)
            if (log_scale and penalized_avg > 0)
            else penalized_avg
        )
        name = ISO3_TO_NAME.get(iso, iso)

        records.append((iso, name, round(z_val, 4), round(penalized_avg, 2), count))
        rosters[iso] = {
            "name": name,
            "avg": round(penalized_avg, 2),
            "count": count,
            "artists": list(zip(group["name"].astype(str), vals.astype("int64").tolist())),
        }

    records.sort(key=lambda r: r[3], reverse=True)

    return {
        "iso": [r[0] for r in records],
        "name": [r[1] for r in records],
        "z": [r[2] for r in records],
        "avg": [r[3] for r in records],
        "count": [r[4] for r in records],
        "rosters": rosters,
    }


def build_interactive_geomap(
    popularity_dir: Path = Path("top_100_popularity_by_country"),
    followers_dir: Path = Path("top_100_followers_by_country"),
    output_html: Path = Path("spotify_top100_geomap.html"),
    top_n: int = 100,
) -> None:
    payload = {
        "popularity": _load_mode_from_folder(
            popularity_dir, metric_col="popularity", top_n=top_n, log_scale=False
        ),
        "followers": _load_mode_from_folder(
            followers_dir, metric_col="followers_total", top_n=top_n, log_scale=True
        ),
    }

    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    output_html.write_text(HTML_TEMPLATE.replace("__DATA_JSON__", safe_json), encoding="utf-8")
    print(f"Saved dual-mode interactive geoplot to {output_html.resolve()}")
    webbrowser.open(output_html.resolve().as_uri())


if __name__ == "__main__":
    build_interactive_geomap()