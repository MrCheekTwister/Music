import json
import os
from pathlib import Path
import webbrowser
import numpy as np
import pandas as pd

INPUT_CSV = Path("billboard_200_enriched.csv")
MAIN_GENRES_HTML = Path("billboard_200_main_genres.html")

MAIN_GENRES = [
    "Rock",
    "Pop",
    "Hip Hop / R&B",
    "Country",
    "Metal / Punk",
    "Electronic / Dance",
    "Jazz / Vocal",
    "Latin / Reggae",
    "Folk / Blues",
    "Soundtrack / Classical",
]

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
}

MAIN_GENRES_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Billboard 200 — Main Genres Over Time (1963–Present)</title>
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
  #header h1 { font-size: 19px; font-weight: 600; letter-spacing: -0.01em; }
  #header p { font-size: 13px; color: #666; margin-top: 3px; }
  #hover-readout {
    font-size: 13.5px;
    font-weight: 600;
    color: #374151;
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 7px;
    padding: 6px 13px;
    min-width: 260px;
    text-align: right;
  }
  #chart { flex: 1; min-height: 0; width: 100%; }
</style>
</head>
<body>
  <div id="header">
    <div>
      <h1>Billboard 200 — Main Genre Share Over Time (1963–Present)</h1>
      <p>Time-Series plot of rank-weighted annual share of genres. Hover any line to highlight its genre; click legend items to toggle.</p>
    </div>
    <div id="hover-readout">Hover a line to inspect genre</div>
  </div>

  <div id="chart"></div>

<script>
  const DATA = __DATA_JSON__;
  const chartDiv = document.getElementById("chart");
  const readout = document.getElementById("hover-readout");
  let activeCurve = null;
  let unhoverTimer = null;

  const traces = DATA.series.map((s) => ({
    x: DATA.years,
    y: s.shares,
    customdata: s.top_albums,
    name: s.genre,
    type: "scatter",
    mode: "lines",
    line: { color: s.color, width: 2.4 },
    opacity: 0.9,
    hovertemplate:
      "<b>%{fullData.name}</b> (%{x})<br>" +
      "Share: <b>%{y:.1f}%</b><br>" +
      "<span style='font-size:11.5px;color:#4b5563'>Top: %{customdata}</span><extra></extra>"
  }));

  const layout = {
    hovermode: "closest",
    margin: { t: 20, r: 24, b: 42, l: 48 },
    xaxis: {
      range: [DATA.years[0], DATA.years[DATA.years.length - 1]],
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
    legend: {
      orientation: "h",
      x: 0,
      y: 1.07,
      xanchor: "left",
      font: { size: 12.5, color: "#111827" }
    },
    hoverlabel: {
      bgcolor: "#ffffff",
      bordercolor: "#d1d5db",
      font: { family: "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size: 13, color: "#111827" }
    },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)"
  };

  Plotly.newPlot(chartDiv, traces, layout, { responsive: true, displayModeBar: false }).then(() => {
    chartDiv.on("plotly_hover", (ev) => {
      if (!ev.points || !ev.points.length) return;
      if (unhoverTimer) {
        clearTimeout(unhoverTimer);
        unhoverTimer = null;
      }
      const pt = ev.points[0];
      const idx = pt.curveNumber;
      const s = DATA.series[idx];

      readout.style.borderColor = s.color;
      readout.innerHTML = `<span style="color:${s.color}">●</span> ${s.genre}: <b>${pt.y.toFixed(1)}%</b> (${pt.x})`;

      if (activeCurve !== idx) {
        activeCurve = idx;
        Plotly.restyle(chartDiv, {
          opacity: DATA.series.map((_, i) => (i === idx ? 1.0 : 0.14)),
          "line.width": DATA.series.map((_, i) => (i === idx ? 4.2 : 1.7))
        });
      }
    });

    chartDiv.on("plotly_unhover", () => {
      unhoverTimer = setTimeout(() => {
        activeCurve = null;
        readout.style.borderColor = "#e5e7eb";
        readout.textContent = "Hover a line to inspect genre";
        Plotly.restyle(chartDiv, {
          opacity: DATA.series.map(() => 0.9),
          "line.width": DATA.series.map(() => 2.4)
        });
      }, 40);
    });
  });
</script>
</body>
</html>
"""


def load_enriched_csv(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df = df.rename(columns={"album_name": "album", "genre": "main_genre"})
    df["chart_week"] = pd.to_datetime(df["billboard_week"], errors="coerce")
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce")
    df = df.dropna(subset=["chart_week", "rank", "album", "artist"]).copy()
    df["rank"] = df["rank"].astype(int)
    df["weight"] = (201.0 - df["rank"]).clip(lower=1.0)
    return df


def build_main_genres_html(df: pd.DataFrame) -> Path:
    sub = df.copy()
    sub["year"] = sub["chart_week"].dt.year
    sub["genres_list"] = [
        [g.strip() for g in str(val).split("|") if g.strip() and g.strip() != "Unknown"]
        for val in sub["main_genre"].fillna("")
    ]

    present_genres = {g for glist in sub["genres_list"] for g in glist}
    ordered_genres = [g for g in MAIN_GENRES if g in present_genres] + sorted(
        present_genres - set(MAIN_GENRES)
    )
    g_to_idx = {g: i for i, g in enumerate(ordered_genres)}

    years = sorted(int(y) for y in sub["year"].unique())
    shares_matrix = np.zeros((len(years), len(ordered_genres)), dtype=float)
    top_albums_by_genre: list[list[str]] = [[] for _ in ordered_genres]

    for y_idx, (_, grp) in enumerate(sub.groupby("year", sort=True)):
        vec = np.zeros(len(ordered_genres), dtype=float)
        tagged_w = 0.0
        album_pts = [dict() for _ in ordered_genres]

        for r in grp.itertuples():
            if not r.genres_list:
                continue
            w_val = float(r.weight)
            tagged_w += w_val
            per_g = w_val / len(r.genres_list)
            label = f"{r.album} ({r.artist})"
            for mg in r.genres_list:
                gi = g_to_idx[mg]
                vec[gi] += per_g
                album_pts[gi][label] = album_pts[gi].get(label, 0.0) + per_g

        if tagged_w > 0:
            shares_matrix[y_idx] = (vec / tagged_w) * 100.0

        for gi in range(len(ordered_genres)):
            top_items = sorted(album_pts[gi].items(), key=lambda kv: -kv[1])[:2]
            top_albums_by_genre[gi].append(
                ", ".join(k for k, _ in top_items) if top_items else "—"
            )

    y_max = max(45.0, float(np.max(shares_matrix)) * 1.08)
    series_payload = [
        {
            "genre": mg,
            "color": GENRE_COLORS.get(mg, "#64748b"),
            "shares": [round(float(v), 2) for v in shares_matrix[:, gi]],
            "top_albums": top_albums_by_genre[gi],
        }
        for gi, mg in enumerate(ordered_genres)
    ]

    payload = {
        "years": years,
        "y_max": round(y_max, 1),
        "series": series_payload,
    }

    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    MAIN_GENRES_HTML.write_text(
        MAIN_GENRES_TEMPLATE.replace("__DATA_JSON__", safe_json), encoding="utf-8"
    )
    return MAIN_GENRES_HTML.resolve()


def main() -> None:
    df = load_enriched_csv(INPUT_CSV)
    genre_html = build_main_genres_html(df)
    print(f"Generated: {genre_html}")

    if hasattr(os, "startfile"):
        os.startfile(genre_html)
    else:
        webbrowser.open(genre_html.as_uri())


if __name__ == "__main__":
    main()