import json
import os
from pathlib import Path
import webbrowser
import numpy as np
import pandas as pd

INPUT_CSV = Path("billboard_200_enriched.csv")
OUTPUT_HTML = Path("billboard_200_release_year_slider.html")
MIN_YEAR = 1950
SLIDER_YEARS = 20

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Billboard 200 — Release Year Distribution Over Time</title>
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
  #stats-strip {
    display: flex;
    gap: 22px;
    flex-shrink: 0;
  }
  .stat-box { text-align: right; }
  .stat-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #777;
    font-weight: 600;
  }
  .stat-val {
    font-size: 17px;
    font-weight: 700;
    color: #8a2257;
    font-variant-numeric: tabular-nums;
  }
  #chart {
    flex: 1;
    min-height: 0;
    width: 100%;
  }
  #controls {
    background: #fafafa;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 12px 18px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .slider-row {
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .step-btns {
    display: inline-flex;
    gap: 6px;
    flex-shrink: 0;
  }
  .step-btn {
    width: 34px;
    height: 32px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: #3d0e36;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    cursor: pointer;
  }
  .step-btn:hover:not(:disabled) { background: #5a1650; }
  .step-btn:disabled {
    opacity: 0.38;
    cursor: default;
  }
  #week-label {
    font-size: 15px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    min-width: 104px;
  }
  #week-slider {
    flex: 1;
    accent-color: #d6496b;
    cursor: pointer;
  }
  .bottom-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    font-size: 12.5px;
    color: #555;
  }
  #oldest-list {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  #oldest-list strong { color: #1a1a1a; }
  .jump-btns {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
  }
  .jump-btn {
    padding: 3px 9px;
    font-size: 11.5px;
    font-weight: 600;
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 5px;
    cursor: pointer;
    color: #333;
  }
  .jump-btn:hover { background: #f3f4f6; }
</style>
</head>
<body>
  <div id="header">
    <div>
      <h1>Billboard 200 — Release Year Histogram (Last 20 Years)</h1>
      <p>Rank-weighted share by original release year (1950–present). Scrub the slider or use ← / → arrow keys.</p>
    </div>
    <div id="stats-strip">
      <div class="stat-box">
        <div class="stat-label">Weighted Avg Age</div>
        <div class="stat-val" id="stat-age">—</div>
      </div>
      <div class="stat-box">
        <div class="stat-label">&gt; 2 Yrs Old Share</div>
        <div class="stat-val" id="stat-2yr">—</div>
      </div>
      <div class="stat-box">
        <div class="stat-label">&gt; 5 Yrs Old Share</div>
        <div class="stat-val" id="stat-5yr">—</div>
      </div>
    </div>
  </div>

  <div id="chart"></div>

  <div id="controls">
    <div class="slider-row">
      <div class="step-btns">
        <button id="prev-btn" class="step-btn" type="button" title="Previous week" aria-label="Previous week">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor"><path d="M3.3 1a.7.7 0 0 1 .7.7v5.15l9.95-5.744a.7.7 0 0 1 1.05.606v12.575a.7.7 0 0 1-1.05.607L4 9.149V14.3a.7.7 0 0 1-.7.7H1.7a.7.7 0 0 1-.7-.7V1.7a.7.7 0 0 1 .7-.7h1.6z"/></svg>
        </button>
        <button id="next-btn" class="step-btn" type="button" title="Next week" aria-label="Next week">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor"><path d="M12.7 1a.7.7 0 0 0-.7.7v5.15L2.05 1.107A.7.7 0 0 0 1 1.712v12.575a.7.7 0 0 0 1.05.607L12 9.149V14.3a.7.7 0 0 0 .7.7h1.6a.7.7 0 0 0 .7-.7V1.7a.7.7 0 0 0-.7-.7h-1.6z"/></svg>
        </button>
      </div>
      <span id="week-label">2026-01-01</span>
      <input id="week-slider" type="range" min="0" max="1" value="0" />
    </div>
    <div class="bottom-row">
      <div id="oldest-list">Oldest charting albums: —</div>
      <div class="jump-btns" id="jump-btns"></div>
    </div>
  </div>

<script>
  const DATA = __DATA_JSON__;
  const slider = document.getElementById("week-slider");
  const prevBtn = document.getElementById("prev-btn");
  const nextBtn = document.getElementById("next-btn");

  slider.max = DATA.weeks.length - 1;
  slider.value = DATA.weeks.length - 1;

  function buildTraces(idx) {
    const w = DATA.weeks[idx];
    return [
      {
        x: DATA.years,
        y: w.shares,
        type: "bar",
        marker: {
          color: "rgba(138, 34, 87, 0.85)",
          line: { color: "#3d0e36", width: 0.6 }
        },
        hovertemplate: "Release Year: <b>%{x}</b><br>Rank-Weighted Share: <b>%{y:.2f}%</b><extra></extra>"
      }
    ];
  }

  const layout = {
    uirevision: "true",
    showlegend: false,
    bargap: 0.14,
    margin: { t: 18, r: 24, b: 44, l: 48 },
    xaxis: {
      title: { text: "Original Release Year", font: { size: 12.5, color: "#333" } },
      range: [DATA.x_min - 0.7, DATA.x_max + 0.7],
      dtick: 5,
      gridcolor: "#f1f3f5",
      zeroline: false
    },
    yaxis: {
      range: [0, DATA.y_max],
      ticksuffix: "%",
      gridcolor: "#f1f3f5",
      zeroline: false
    },
    shapes: [],
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  };

  function renderWeek(idx) {
    idx = Math.max(0, Math.min(DATA.weeks.length - 1, idx));
    slider.value = idx;
    prevBtn.disabled = idx <= 0;
    nextBtn.disabled = idx >= DATA.weeks.length - 1;
    const w = DATA.weeks[idx];

    document.getElementById("week-label").textContent = w.date;
    document.getElementById("stat-age").textContent = `${w.avg_age.toFixed(1)} yrs`;
    document.getElementById("stat-2yr").textContent = `${w.share_2yr.toFixed(1)}%`;
    document.getElementById("stat-5yr").textContent = `${w.share_5yr.toFixed(1)}%`;
    document.getElementById("oldest-list").innerHTML =
      `<strong>Oldest on chart:</strong> ${w.oldest}`;

    const chartYear = parseInt(w.date.slice(0, 4), 10);
    const frameLayout = Object.assign({}, layout, {
      shapes: [{
        type: "line",
        x0: chartYear + 0.5,
        x1: chartYear + 0.5,
        y0: 0,
        y1: DATA.y_max,
        line: { color: "#3d0e36", width: 1.2, dash: "dot" }
      }]
    });

    Plotly.react("chart", buildTraces(idx), frameLayout, { responsive: true, displayModeBar: false });
  }

  const jumpContainer = document.getElementById("jump-btns");
  DATA.year_jumps.forEach(([yr, idx]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "jump-btn";
    btn.textContent = yr;
    btn.onclick = () => renderWeek(idx);
    jumpContainer.appendChild(btn);
  });

  prevBtn.addEventListener("click", () => renderWeek(parseInt(slider.value, 10) - 1));
  nextBtn.addEventListener("click", () => renderWeek(parseInt(slider.value, 10) + 1));
  slider.addEventListener("input", () => renderWeek(parseInt(slider.value, 10)));

  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") renderWeek(parseInt(slider.value, 10) - 1);
    if (e.key === "ArrowRight") renderWeek(parseInt(slider.value, 10) + 1);
  });

  Plotly.newPlot("chart", buildTraces(DATA.weeks.length - 1), layout, {
    responsive: true,
    displayModeBar: false
  }).then(() => renderWeek(DATA.weeks.length - 1));
</script>
</body>
</html>
"""


def build_release_year_slider() -> None:
    df = pd.read_csv(INPUT_CSV).rename(columns={"album_name": "album"})
    df["chart_week"] = pd.to_datetime(df["billboard_week"], errors="coerce")
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    df = df.dropna(subset=["chart_week", "rank", "album", "artist", "release_year"]).copy()

    df["rank"] = df["rank"].astype("int64")
    df["release_year"] = df["release_year"].astype("int64").clip(lower=MIN_YEAR)
    df["weight"] = (201.0 - df["rank"]).clip(lower=1.0)

    df["album_key"] = (
        df["album"].astype(str).str.lower().str.strip()
        + " ||| "
        + df["artist"].astype(str).str.lower().str.strip()
    )
    first_seen = df.groupby("album_key")["chart_week"].transform("min")
    first_chart_year = first_seen.dt.year

    df["release_year_exact"] = np.where(
        df["release_year"] < first_chart_year,
        df["release_year"].astype(float) + 0.5,
        first_chart_year.astype(float) + (first_seen.dt.dayofyear - 1) / 365.25,
    )
    df["chart_year_exact"] = df["chart_week"].dt.year + (df["chart_week"].dt.dayofyear - 1) / 365.25
    df["age_years"] = (df["chart_year_exact"] - df["release_year_exact"]).clip(lower=0.0)

    max_week = df["chart_week"].max()
    cutoff_week = max_week - pd.DateOffset(years=SLIDER_YEARS)
    recent = df[df["chart_week"] >= cutoff_week].sort_values(["chart_week", "rank"])

    max_year = int(max_week.year)
    years = np.arange(MIN_YEAR, max_year + 1, dtype=int)
    n_years = len(years)

    weeks_payload = []
    year_to_first_idx: dict[int, int] = {}

    for idx, (c_week, grp) in enumerate(recent.groupby("chart_week", sort=True)):
        yr_num = int(c_week.year)
        if yr_num not in year_to_first_idx:
            year_to_first_idx[yr_num] = idx

        rel_idx = grp["release_year"].to_numpy(dtype=int) - MIN_YEAR
        w = grp["weight"].to_numpy()
        w_sum = float(w.sum())

        hist_pct = np.bincount(rel_idx, weights=w, minlength=n_years) * (100.0 / w_sum)

        ages = grp["age_years"].to_numpy()
        avg_age = float(np.sum(ages * w) / w_sum)
        share_2yr = float(100.0 * np.sum(w[ages > 2.0]) / w_sum)
        share_5yr = float(100.0 * np.sum(w[ages > 5.0]) / w_sum)

        oldest_rows = grp.sort_values(["release_year", "rank"]).head(4)
        oldest_str = " · ".join(
            f"#{int(r.rank)} {r.album} — {r.artist} ({int(r.release_year)})"
            for r in oldest_rows.itertuples()
        )

        weeks_payload.append({
            "date": c_week.strftime("%Y-%m-%d"),
            "shares": [round(float(v), 2) for v in hist_pct],
            "avg_age": round(avg_age, 2),
            "share_2yr": round(share_2yr, 1),
            "share_5yr": round(share_5yr, 1),
            "oldest": oldest_str,
        })

    y_max = max(max(w["shares"]) for w in weeks_payload) * 1.08
    jump_years = sorted(yr for yr in year_to_first_idx if yr % 4 == 0 or yr == max_year)
    payload = {
        "years": years.tolist(),
        "x_min": MIN_YEAR,
        "x_max": max_year,
        "y_max": round(float(y_max), 2),
        "year_jumps": [[str(yr), year_to_first_idx[yr]] for yr in jump_years],
        "weeks": weeks_payload,
    }

    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    OUTPUT_HTML.write_text(HTML_TEMPLATE.replace("__DATA_JSON__", safe_json), encoding="utf-8")
    resolved = OUTPUT_HTML.resolve()
    print(f"Saved {len(weeks_payload)}-week Billboard 200 histogram slider to {resolved}")

    if hasattr(os, "startfile"):
        os.startfile(resolved)
    else:
        webbrowser.open(resolved.as_uri())


if __name__ == "__main__":
    build_release_year_slider()