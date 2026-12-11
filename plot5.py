import json
import os
from pathlib import Path
import webbrowser
import pandas as pd

INPUT_CSV = Path("billboard_200_enriched.csv")
OUTPUT_HTML = Path("billboard_200_top200_beeswarm.html")
TOP_N = 200

# Consistent 10-genre palette from Plot 4
GENRE_COLORS = {
    "Rock": "#1d4ed8",                   # Royal Blue
    "Pop": "#e11d48",                    # Crimson Red
    "Hip Hop / R&B": "#7e22ce",          # Deep Purple
    "Country": "#ea580c",                # Vivid Orange
    "Metal / Punk": "#171717",           # Charcoal Black
    "Electronic / Dance": "#06b6d4",     # Bright Cyan
    "Jazz / Vocal": "#ca8a04",           # Ochre Gold
    "Latin / Reggae": "#16a34a",         # Emerald Green
    "Folk / Blues": "#854d0e",           # Warm Brown
    "Soundtrack / Classical": "#db2777", # Hot Magenta
    "Unknown": "#64748b",                # Slate Gray
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Billboard 200 — Top 200 Albums Longevity &amp; Dominance</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1a1a1a;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    height: 100vh;
    padding: 18px 28px 20px;
    overflow: hidden;
  }
  #header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 20px;
    padding-bottom: 10px;
    border-bottom: 1px solid #e5e7eb;
  }
  #header h1 {
    font-size: 19px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }
  #header p {
    font-size: 13px;
    color: #666;
    margin-top: 3px;
  }
  .header-toggles {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }
  .toggle-group {
    display: inline-flex;
    border: 1px solid #d1d5db;
    border-radius: 7px;
    overflow: hidden;
  }
  .toggle-btn {
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
    background: #ffffff;
    color: #4b5563;
    border: none;
    cursor: pointer;
    transition: background 0.12s ease, color 0.12s ease;
  }
  .toggle-btn + .toggle-btn {
    border-left: 1px solid #e5e7eb;
  }
  .toggle-btn:hover:not(.active) {
    background: #f9fafb;
    color: #111827;
  }
  .toggle-btn.active {
    background: #111827;
    color: #ffffff;
  }
  #legend-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 14px;
    padding: 10px 0 4px;
    font-size: 12px;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    padding: 2px 6px;
    border-radius: 5px;
    color: #1f2937;
    user-select: none;
  }
  .legend-item:hover { background: #f3f4f6; }
  .legend-item.dimmed { opacity: 0.35; }
  .legend-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  #main-area {
    flex: 1;
    min-height: 0;
    display: flex;
    gap: 20px;
    padding-top: 6px;
  }
  #chart-wrap {
    flex: 1;
    min-width: 0;
    min-height: 0;
    position: relative;
  }
  #chart {
    width: 100%;
    height: 100%;
  }
  #album-card {
    width: 325px;
    flex-shrink: 0;
    background: #fafafa;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 14px;
  }
  .card-top {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .card-rank-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .longevity-badge {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #8a2257;
    background: rgba(138, 34, 87, 0.1);
    padding: 3px 8px;
    border-radius: 5px;
  }
  .nav-arrows {
    display: inline-flex;
    gap: 4px;
  }
  .nav-arrow {
    width: 26px;
    height: 24px;
    border: 1px solid #d1d5db;
    background: #ffffff;
    border-radius: 5px;
    cursor: pointer;
    font-size: 12px;
    color: #374151;
  }
  .nav-arrow:hover:not(:disabled) { background: #f3f4f6; }
  .nav-arrow:disabled { opacity: 0.35; cursor: default; }
  #card-title {
    font-size: 18px;
    font-weight: 700;
    line-height: 1.25;
    color: #111827;
  }
  #card-artist {
    font-size: 14px;
    font-weight: 500;
    color: #4b5563;
    margin-top: -4px;
  }
  #card-genres {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 2px;
  }
  .genre-pill {
    font-size: 11.5px;
    font-weight: 600;
    color: #ffffff;
    padding: 3px 9px;
    border-radius: 999px;
  }
  .metrics-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    border-top: 1px solid #e5e7eb;
    padding-top: 14px;
  }
  .metric-cell {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 9px 11px;
  }
  .metric-lbl {
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #6b7280;
    font-weight: 600;
  }
  .metric-val {
    font-size: 16px;
    font-weight: 700;
    color: #111827;
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
  }
  .metric-val.highlight { color: #8a2257; }
  .card-footer {
    border-top: 1px solid #e5e7eb;
    padding-top: 10px;
    font-size: 12px;
    color: #6b7280;
    line-height: 1.5;
  }
  .card-footer strong { color: #1f2937; }
</style>
</head>
<body>
  <div id="header">
    <div>
      <h1 id="main-title">Billboard 200 — Top 200 Longest-Charting Albums (1963–Present)</h1>
      <p id="main-subtitle">1D beeswarm of cumulative weeks on chart. Click any album dot to inspect its data card, or use ← / → keys.</p>
    </div>
    <div class="header-toggles">
      <div class="toggle-group" role="group" aria-label="Metric mode">
        <button id="btn-weeks" class="toggle-btn active" type="button">Weeks Charted</button>
        <button id="btn-points" class="toggle-btn" type="button">Rank Points</button>
      </div>
      <div class="toggle-group" role="group" aria-label="Axis scale">
        <button id="btn-log" class="toggle-btn active" type="button">Log Scale</button>
        <button id="btn-lin" class="toggle-btn" type="button">Linear Scale</button>
      </div>
    </div>
  </div>

  <div id="legend-bar"></div>

  <div id="main-area">
    <div id="chart-wrap">
      <div id="chart"></div>
    </div>

    <aside id="album-card" aria-live="polite">
      <div class="card-top">
        <div class="card-rank-row">
          <span class="longevity-badge" id="card-badge">#1 by Weeks</span>
          <div class="nav-arrows">
            <button id="card-prev" class="nav-arrow" type="button" title="Higher rank (←)">◀</button>
            <button id="card-next" class="nav-arrow" type="button" title="Lower rank (→)">▶</button>
          </div>
        </div>
        <div id="card-title">—</div>
        <div id="card-artist">—</div>
        <div id="card-genres"></div>

        <div class="metrics-grid">
          <div class="metric-cell">
            <div class="metric-lbl">Weeks Charted</div>
            <div class="metric-val highlight" id="m-weeks">—</div>
          </div>
          <div class="metric-cell">
            <div class="metric-lbl">Rank Points</div>
            <div class="metric-val" id="m-points">—</div>
          </div>
          <div class="metric-cell">
            <div class="metric-lbl">Peak Rank</div>
            <div class="metric-val" id="m-peak">—</div>
          </div>
          <div class="metric-cell">
            <div class="metric-lbl">Release Year</div>
            <div class="metric-val" id="m-rel">—</div>
          </div>
          <div class="metric-cell">
            <div class="metric-lbl">Debut Rank</div>
            <div class="metric-val" id="m-debut">—</div>
          </div>
          <div class="metric-cell">
            <div class="metric-lbl">Avg Rank</div>
            <div class="metric-val" id="m-avg-rank">—</div>
          </div>
        </div>
      </div>

      <div class="card-footer" id="card-footer">—</div>
    </aside>
  </div>

<script>
  const DATASETS = __DATA_JSON__;
  const GENRE_COLORS = __COLORS_JSON__;
  const chartDiv = document.getElementById("chart");

  let metricMode = "weeks"; // "weeks" | "points"
  let isLog = true;
  let selectedIdx = 0;
  let activeGenreFilter = null;

  function activeAlbums() {
    return DATASETS[metricMode];
  }

  // Deterministic 1D exact circle-packing beeswarm in pixel space
  function computeBeeswarmY(xVals, xMin, xMax, widthPx, radiusPx) {
    const d = radiusPx * 2 + 1.8;
    const order = xVals.map((_, i) => i).sort((a, b) => xVals[a] - xVals[b]);
    const placed = []; // { px, py }
    const yOut = new Array(xVals.length).fill(0);

    for (const idx of order) {
      const px = ((xVals[idx] - xMin) / (xMax - xMin)) * widthPx;
      const candidates = [0];

      for (const p of placed) {
        const dx = Math.abs(px - p.px);
        if (dx < d) {
          const dy = Math.sqrt(d * d - dx * dx);
          candidates.push(p.py + dy, p.py - dy);
        }
      }

      candidates.sort((a, b) => Math.abs(a) - Math.abs(b));
      let chosenY = 0;
      for (const cy of candidates) {
        let overlaps = false;
        for (const p of placed) {
          const dx = px - p.px;
          const dy = cy - p.py;
          if (dx * dx + dy * dy < (d - 0.05) * (d - 0.05)) {
            overlaps = true;
            break;
          }
        }
        if (!overlaps) {
          chosenY = cy;
          break;
        }
      }

      placed.push({ px, py: chosenY });
      yOut[idx] = chosenY;
    }
    return yOut;
  }

  function buildLogTicks(minVal, maxVal) {
    const candidates = [
      100, 150, 200, 300, 400, 500, 700, 1000,
      10000, 15000, 20000, 30000, 40000, 50000, 75000, 100000, 150000
    ];
    const filtered = candidates.filter((v) => v >= minVal * 0.9 && v <= maxVal * 1.12);
    return {
      tickvals: filtered,
      ticktext: filtered.map((v) => v.toLocaleString())
    };
  }

  function rebuildLegend() {
    const albums = activeAlbums();
    const presentGenres = [...new Set(albums.map((a) => a.primary_genre))];
    if (activeGenreFilter && !presentGenres.includes(activeGenreFilter)) {
      activeGenreFilter = null;
    }

    const legendBar = document.getElementById("legend-bar");
    legendBar.innerHTML = "";
    presentGenres.forEach((g) => {
      const item = document.createElement("div");
      item.className = "legend-item";
      if (activeGenreFilter !== null && g !== activeGenreFilter) {
        item.classList.add("dimmed");
      }
      item.innerHTML = `<span class="legend-dot" style="background:${GENRE_COLORS[g] || "#64748b"}"></span><span>${g}</span>`;
      item.onclick = () => {
        activeGenreFilter = activeGenreFilter === g ? null : g;
        document.querySelectorAll(".legend-item").forEach((el) => {
          el.classList.toggle("dimmed", activeGenreFilter !== null && el.textContent !== activeGenreFilter);
        });
        renderChart();
      };
      legendBar.appendChild(item);
    });
  }

  function updateCard(idx) {
    const albums = activeAlbums();
    selectedIdx = Math.max(0, Math.min(albums.length - 1, idx));
    const a = albums[selectedIdx];

    const badgeSuffix = metricMode === "weeks" ? "by Weeks" : "by Rank Points";
    document.getElementById("card-badge").textContent = `#${a.mode_rank} ${badgeSuffix}`;
    document.getElementById("card-prev").disabled = selectedIdx <= 0;
    document.getElementById("card-next").disabled = selectedIdx >= albums.length - 1;
    document.getElementById("card-title").textContent = a.album;
    document.getElementById("card-artist").textContent = a.artist;

    const genreWrap = document.getElementById("card-genres");
    genreWrap.innerHTML = "";
    a.genres.forEach((g) => {
      const pill = document.createElement("span");
      pill.className = "genre-pill";
      pill.style.background = GENRE_COLORS[g] || "#64748b";
      pill.textContent = g;
      genreWrap.appendChild(pill);
    });

    const weeksEl = document.getElementById("m-weeks");
    const pointsEl = document.getElementById("m-points");
    weeksEl.textContent = `${a.weeks.toLocaleString()} wks`;
    pointsEl.textContent = a.points.toLocaleString();
    weeksEl.classList.toggle("highlight", metricMode === "weeks");
    pointsEl.classList.toggle("highlight", metricMode === "points");

    document.getElementById("m-peak").textContent = `#${a.peak_rank}`;
    document.getElementById("m-rel").textContent = a.release_year;
    document.getElementById("m-debut").textContent = `#${a.debut_rank}`;
    document.getElementById("m-avg-rank").textContent = `#${a.avg_rank.toFixed(1)}`;

    document.getElementById("card-footer").innerHTML =
      `Charted <strong>${a.first_week}</strong> to <strong>${a.last_week}</strong><br>` +
      `Avg. points per week: <strong>${(a.points / a.weeks).toFixed(1)}</strong> (201 − rank)`;
  }

  function renderChart() {
    const albums = activeAlbums();
    const isWeeks = metricMode === "weeks";

    document.getElementById("main-title").textContent = isWeeks
      ? "Billboard 200 — Top 200 Longest-Charting Albums (1963–Present)"
      : "Billboard 200 — Top 200 Albums by Cumulative Rank Points (1963–Present)";
    document.getElementById("main-subtitle").textContent = isWeeks
      ? "1D beeswarm of cumulative weeks on chart. Click any album dot to inspect its data card, or use ← / → keys."
      : "1D beeswarm of cumulative rank points (201 − rank). Click any album dot to inspect its data card, or use ← / → keys.";

    const rect = chartDiv.getBoundingClientRect();
    const plotWidth = Math.max(480, rect.width - 56);
    const plotHeight = Math.max(320, rect.height - 64);

    const rawVals = albums.map((a) => (isWeeks ? a.weeks : a.points));
    const xVals = isLog ? rawVals.map((v) => Math.log10(v)) : rawVals;
    const minVal = Math.min(...rawVals);
    const maxVal = Math.max(...rawVals);

    const xMin = isLog ? Math.log10(minVal * 0.93) : Math.max(0, minVal - (maxVal - minVal) * 0.05);
    const xMax = isLog ? Math.log10(maxVal * 1.1) : maxVal + (maxVal - minVal) * 0.06;

    const yPx = computeBeeswarmY(xVals, xMin, xMax, plotWidth, 5.4);
    const halfH = plotHeight / 2;

    const colors = albums.map((a) => {
      const base = GENRE_COLORS[a.primary_genre] || "#64748b";
      if (activeGenreFilter && !a.genres.includes(activeGenreFilter)) {
        return "rgba(203, 213, 225, 0.35)";
      }
      return base;
    });

    const sizes = albums.map((_, i) => (i === selectedIdx ? 14.5 : 10.2));
    const lineWidths = albums.map((_, i) => (i === selectedIdx ? 2.4 : 0.8));
    const lineColors = albums.map((_, i) => (i === selectedIdx ? "#111827" : "#ffffff"));

    const trace = {
      x: rawVals,
      y: yPx,
      customdata: albums.map((a) => [
        a.mode_rank,
        a.album,
        a.artist,
        a.weeks.toLocaleString(),
        a.points.toLocaleString(),
        a.peak_rank,
        a.genres.join(" | ")
      ]),
      type: "scatter",
      mode: "markers",
      marker: {
        size: sizes,
        color: colors,
        line: { color: lineColors, width: lineWidths }
      },
      hovertemplate:
        "<b>#%{customdata[0]} · %{customdata[1]}</b><br>" +
        "%{customdata[2]}<br>" +
        "Weeks: <b>%{customdata[3]}</b> · Points: <b>%{customdata[4]}</b> · Peak: <b>#%{customdata[5]}</b><br>" +
        "<span style='font-size:11px;color:#4b5563'>%{customdata[6]} (click for card)</span><extra></extra>"
    };

    const logTicks = isLog ? buildLogTicks(minVal, maxVal) : {};

    const layout = {
      hovermode: "closest",
      showlegend: false,
      margin: { t: 16, r: 24, b: 48, l: 24 },
      xaxis: {
        title: {
          text: isWeeks ? "Total Weeks on Billboard 200" : "Cumulative Rank Points (∑ 201 − rank)",
          font: { size: 12.5, color: "#333" }
        },
        type: isLog ? "log" : "linear",
        range: [xMin, xMax],
        tickvals: isLog ? logTicks.tickvals : undefined,
        ticktext: isLog ? logTicks.ticktext : undefined,
        gridcolor: "#f1f3f5",
        zeroline: false
      },
      yaxis: {
        range: [-halfH, halfH],
        visible: false,
        zeroline: false
      },
      shapes: [{
        type: "line",
        xref: "paper",
        x0: 0,
        x1: 1,
        y0: 0,
        y1: 0,
        line: { color: "#e5e7eb", width: 1 }
      }],
      hoverlabel: {
        bgcolor: "#ffffff",
        bordercolor: "#d1d5db",
        font: { family: "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size: 12.5, color: "#111827" }
      },
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)"
    };

    Plotly.react(chartDiv, [trace], layout, { responsive: true, displayModeBar: false });
  }

  function switchMetricMode(newMode) {
    if (metricMode === newMode) return;
    const prevAlbumId = activeAlbums()[selectedIdx]?.id;
    metricMode = newMode;

    document.getElementById("btn-weeks").classList.toggle("active", metricMode === "weeks");
    document.getElementById("btn-points").classList.toggle("active", metricMode === "points");

    const nextList = activeAlbums();
    const preservedIdx = prevAlbumId ? nextList.findIndex((a) => a.id === prevAlbumId) : -1;
    selectedIdx = preservedIdx >= 0 ? preservedIdx : 0;

    rebuildLegend();
    updateCard(selectedIdx);
    renderChart();
  }

  // Metric mode toggle buttons
  document.getElementById("btn-weeks").onclick = () => switchMetricMode("weeks");
  document.getElementById("btn-points").onclick = () => switchMetricMode("points");

  // Scale toggle buttons
  const btnLog = document.getElementById("btn-log");
  const btnLin = document.getElementById("btn-lin");
  btnLog.onclick = () => {
    if (isLog) return;
    isLog = true;
    btnLog.classList.add("active");
    btnLin.classList.remove("active");
    renderChart();
  };
  btnLin.onclick = () => {
    if (!isLog) return;
    isLog = false;
    btnLin.classList.add("active");
    btnLog.classList.remove("active");
    renderChart();
  };

  // Card steppers & keyboard navigation
  document.getElementById("card-prev").onclick = () => {
    updateCard(selectedIdx - 1);
    renderChart();
  };
  document.getElementById("card-next").onclick = () => {
    updateCard(selectedIdx + 1);
    renderChart();
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") {
      updateCard(selectedIdx - 1);
      renderChart();
    } else if (e.key === "ArrowRight") {
      updateCard(selectedIdx + 1);
      renderChart();
    }
  });

  window.addEventListener("resize", renderChart);

  rebuildLegend();
  updateCard(0);
  renderChart();
  chartDiv.on("plotly_click", (ev) => {
    if (!ev.points || !ev.points.length) return;
    updateCard(ev.points[0].pointIndex);
    renderChart();
  });
</script>
</body>
</html>
"""


def serialize_top_albums(grouped: pd.DataFrame, sort_cols: list[str], ascending: list[bool]) -> list[dict]:
    top_df = grouped.sort_values(sort_cols, ascending=ascending).head(TOP_N).reset_index(drop=True)
    records = []
    for idx, r in enumerate(top_df.itertuples(), start=1):
        genres = [g.strip() for g in str(r.main_genre).split("|") if g.strip()]
        if not genres:
            genres = ["Unknown"]
        records.append({
            "id": f"{r.album_norm} ||| {r.artist_norm}",
            "mode_rank": idx,
            "album": str(r.album),
            "artist": str(r.artist),
            "weeks": int(r.weeks),
            "points": int(r.points),
            "peak_rank": int(r.peak_rank),
            "debut_rank": int(r.debut_rank),
            "avg_rank": round(float(r.avg_rank), 1),
            "first_week": r.first_week.strftime("%Y-%m-%d"),
            "last_week": r.last_week.strftime("%Y-%m-%d"),
            "release_year": int(r.release_year),
            "genres": genres,
            "primary_genre": genres[0],
        })
    return records


def build_top200_beeswarm() -> None:
    df = pd.read_csv(INPUT_CSV).rename(columns={"album_name": "album", "genre": "main_genre"})
    df["chart_week"] = pd.to_datetime(df["billboard_week"], errors="coerce")
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    df = df.dropna(subset=["chart_week", "rank", "album", "artist", "release_year"]).copy()

    df["rank"] = df["rank"].astype(int)
    df["release_year"] = df["release_year"].astype(int)
    df["points"] = (201 - df["rank"]).clip(lower=1)
    df["main_genre"] = df["main_genre"].fillna("Unknown").astype(str)

    df["album_norm"] = df["album"].astype(str).str.lower().str.strip()
    df["artist_norm"] = df["artist"].astype(str).str.lower().str.strip()

    df = df.sort_values(["chart_week", "rank"])

    grouped = df.groupby(["album_norm", "artist_norm"], as_index=False).agg(
        album=("album", lambda s: s.mode().iloc[0]),
        artist=("artist", lambda s: s.mode().iloc[0]),
        weeks=("chart_week", "nunique"),
        points=("points", "sum"),
        peak_rank=("rank", "min"),
        debut_rank=("rank", "first"),
        avg_rank=("rank", "mean"),
        first_week=("chart_week", "min"),
        last_week=("chart_week", "max"),
        release_year=("release_year", "min"),
        main_genre=("main_genre", lambda s: s.mode().iloc[0]),
    )

    datasets = {
        "weeks": serialize_top_albums(
            grouped, ["weeks", "peak_rank", "points"], [False, True, False]
        ),
        "points": serialize_top_albums(
            grouped, ["points", "peak_rank", "weeks"], [False, True, False]
        ),
    }

    safe_data = json.dumps(datasets, ensure_ascii=False).replace("</", "<\\/")
    safe_colors = json.dumps(GENRE_COLORS, ensure_ascii=False)

    html = HTML_TEMPLATE.replace("__DATA_JSON__", safe_data).replace("__COLORS_JSON__", safe_colors)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    resolved = OUTPUT_HTML.resolve()
    print(f"Saved Top {TOP_N} albums beeswarm to {resolved}")

    if hasattr(os, "startfile"):
        os.startfile(resolved)
    else:
        webbrowser.open(resolved.as_uri())


if __name__ == "__main__":
    build_top200_beeswarm()