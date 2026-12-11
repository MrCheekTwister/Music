# Music Consumption, Genre Diversity & The Catalog Shift

An empirical data-visualization project exploring two connected angles of modern music consumption:

1. **Cross-National Artist Supply & Genre Diversity (Plots 1–2):** Examining how music production, listener attention, and genre concentration vary across countries using global Spotify artist metadata.
2. **Historical Chart Physics & The Catalog Shift (Plots 3–5):** Tracking 60+ years of weekly **Billboard 200** data (1963–present) to see how streaming rewired album longevity, release-year age distributions, and macro-genre dominance.

> **Live Interactive Plots (GitHub Pages):**  
> Once GitHub Pages is enabled on `main`, each HTML visualization can be explored directly in the browser:
> - [Plot 3 — Original Release Year Histogram Slider (Last 20 Years)](https://mrcheektwister.github.io/Music/billboard_200_release_year_slider.html)
> - [Plot 4 — Main Genre Share Over Time (1963–Present)](https://mrcheektwister.github.io/Music/billboard_200_main_genres.html)
> - [Plot 5 — Top 200 Albums Longevity & Dominance Beeswarm](https://mrcheektwister.github.io/Music/billboard_200_top200_beeswarm.html)
> *(Update the filenames above if your HTML outputs live inside a subfolder.)*

---

## Repository Structure & Data Pipeline

Because the project bridges two fundamentally different kinds of data—a static cross-sectional snapshot of global artists and a multi-decade weekly chart archive—the repository is split into two pipelines:

```text
Music/
├── scripts/                  # Data enrichment & HTML/static plot generators
├── data/                     # Precomputed CSVs (billboard_200_enriched.csv, etc.)
├── *.html                    # Standalone interactive Plotly visualizations
└── README.md
```

### Data Sources
- **Global Spotify Artist & Genre Metadata (Plots 1–2):** Sourced from Spotify Web API artist snapshots (`artists_with_genres_by_country/*.csv` / `artist_genres.parquet`), containing artist follower counts, 0–100 popularity scores, country-of-origin mappings, and Spotify micro-genre tags.
- **Billboard 200 Weekly Archive (Plots 3–5):** Sourced from [`utdata/rwd-billboard-data`](https://github.com/utdata/rwd-billboard-data) (`billboard-200-current.csv`), covering every weekly Top 200 chart from August 1963 onward.
- **Genre Taxonomy & Metadata Resolution (Plots 3–5):**
  - Raw album and artist genre tags resolved via the **MusicBrainz** (`release-group` first-release dates and community tags), **Deezer**, and **Apple iTunes** metadata endpoints.
  - Subgenres normalized into **10 mutually exclusive macro-genres** (`Rock`, `Pop`, `Hip Hop / R&B`, `Country`, `Metal / Punk`, `Electronic / Dance`, `Jazz / Vocal`, `Latin / Reggae`, `Folk / Blues`, `Soundtrack / Classical`) using the [`UniversalSyntropy/music-genre-taxonomy`](https://github.com/UniversalSyntropy/music-genre-taxonomy) parent-child graph.

---

## Part I: Global Artist Supply & Genre Diversity (Plots 1–2)

### Conceptualizing Spotify Metrics
- **Popularity Score (`0–100`):** Spotify's popularity score is a proprietary, recency-weighted index calculated from recent stream counts relative to the platform's global catalog. Because it is **non-linear** (roughly logarithmic in listener volume), taking a simple arithmetic mean across artists is misleading—a jump from `70` to `85` represents millions more monthly listeners than a jump from `15` to `30`.
- **Rough Monthly Listener Intuition:** As an empirical rule of thumb on Spotify, a popularity score around `30` corresponds to roughly ~5,000–15,000 monthly listeners (clearing hobbyist/inactive noise), `50` corresponds to ~100k–300k, `70` to ~2M–5M, and `85+` to tens of millions of global monthly listeners.
- **Compositional Thresholds (`pop30`, `follow15k`):** To avoid letting millions of zero-stream bedroom uploads distort cross-country comparisons, compositional views filter to active thresholds such as `popularity >= 30` (`pop30`) or `followers_total >= 15,000` (`follow15k`), contrasting raw artist supply against listener-weighted demand.

### Measuring Genre Diversity
- **Gini–Simpson Diversity Index ($1 - \sum p_i^2$):** Measures the probability that two randomly drawn artists (or two follower-weighted listener shares) from a country belong to *different* genres. Values near `0` indicate a monoculture dominated by a single genre; values approaching `1` indicate high stylistic heterogeneity.
- **Effective Number of Genres ($N_{\text{eff}} = \frac{1}{\sum p_i^2}$):** Converts the Gini–Simpson concentration into an intuitive count—representing how many equally sized genres would produce the observed level of concentration.

### Key Analytical Finding: Why Hip Hop Leads by Artist Count, Not Listener Share
When comparing raw artist counts against follower- or popularity-weighted shares across countries, **Hip Hop / Rap consistently accounts for a much larger share of total artists than of total listeners**:
1. **Low Barrier to Entry (Supply Side):** Recording a rap track requires minimal vocal training or live instrumentation—a beat, a microphone, and lyrics are enough to publish to Spotify. Pop, Rock, and Electronic production typically carry higher studio, instrumental, or vocal barriers.
2. **Winner-Take-Most Attention (Demand Side):** Because entry is so accessible, the long tail of Hip Hop artists is enormous, diluting average listeners per artist. Meanwhile, listener demand concentrates heavily around global Pop and superstar crossovers.

### Data Limitations & Caveats (Plots 1–2)
- **Post-2023 Tag Freeze (`genre_count == 0`):** Newer Gen-Z and Gen-Alpha breakout artists (for example, Hungarian rap/trap acts such as *Pogány Induló*, *Beton.Hofi*, or *KKevin*) frequently have zero rows in `artist_genres.parquet` because Spotify largely stopped expanding niche regional micro-tags after laying off its genre-taxonomy team.
- **Fragmented & Redundant Genre Labels:** Platform genre tags suffer from inconsistent granularity and spelling variants—e.g., `pop` vs. `pop music`, `hip hop` vs. `hip-hop`, or compound subgenres like `pop rock` appearing without a parent `pop` tag—requiring careful normalization before computing diversity indices.

---

## Part II: Billboard 200 Catalog Shift & Genre Trajectories (Plots 3–5)

### Enriched Dataset Construction (`billboard_200_enriched.csv`)
Raw Billboard chart rows contain only `chart_week`, `current_week` (rank), `title`, and `performer`. To analyze album age and genre evolution rigorously, each chart entry is enriched with:
- **Rank-Weighted Inverse Points ($w_i = 201 - r_i$):** Gives a `#1` album `200` points and a `#200` album `1` point, ensuring weekly and annual shares reflect actual chart dominance rather than treating `#1` and `#199` equally.
- **Original Release Year Resolution:** Streaming APIs frequently stamp classic records with the date of a modern remaster. To recover true original release years, the pipeline queries MusicBrainz `release-group` first-release dates and enforces the physical upper-bound constraint:
  $$Y_{\text{final}} = \min\Big(Y_{\text{metadata}},\; Y_{\text{first\_chart}}\Big)$$
- **Historical Chart Rule Adjustments:**
  - Between **May 1991 and December 2009**, Billboard banned catalog albums older than 18 months from the main Billboard 200 (moving them to the separate *Top Pop Catalog Albums* chart).
  - Pre-1964 and holiday classics (*Elvis Presley*, early *Beatles*, *Bing Crosby*, *Nat King Cole*) were explicitly anchored to their true 1950s–early-1960s LP release years.
  - Because reissues, deluxe editions, and greatest-hits packages are mapped back to their original album release year where matched, occasional older release years still surface inside the 1991–2009 window when a newly packaged edition temporarily qualified for the main chart.

### Analytical Observations: Why Did the Charts Get Older?
While one might initially suspect that popular songs simply stay on the charts longer, the release-year histogram slider (Plot 3) points to two distinct structural inflection points where catalog consumption surged:

1. **The Early-2010s Streaming & YouTube Transition (2010–2014):** Following Billboard's December 2009 repeal of the catalog ban and the rise of YouTube and early on-demand streaming, music discovery broke free from terrestrial radio rotation and physical CD retail shelves—allowing legacy records to re-enter the Top 200 continuously.
2. **The COVID / Post-COVID Surge (2020–Present):** During and after the pandemic, older albums captured an unprecedented share of weekly chart points. Several forces likely reinforced one another: algorithmic recommendation loops on Spotify and YouTube Music surfacing proven back-catalog tracks, social-media rediscovery cycles, and a broader cultural shift in listening habits.
3. **Fragmentation & Declining "New-Release Monoculture":** Today there are vastly more artists and micro-genres accessible on demand, and far fewer monolithic "categorical" superstars commanding universal attention. Because modern listeners sample across wider stylistic territories rather than converging exclusively on whatever was released this Friday, newly released albums face structurally stiffer competition from 50 years of instantly accessible music history.

### Known Genre Mislabels & Edge Cases (Plots 3–5)
Automated taxonomy mapping across ~20,000+ historical albums inevitably produces edge-case errors and missing labels that remain visible in the data:
- **Missing Metadata (`Unknown`):** Some major releases lack clean automated tag matches in the lookup pass—for example:
  `2004-10-30, 7, American Idiot, Green Day, 2004, Unknown`
- **Taxonomy & Cross-Tag Collisions:** Multi-genre or legacy crossover credits can trigger unexpected macro-genre assignments under strict rule precedence—such as *Frank Sinatra* mapping to `Electronic / Dance` (via lounge/remix/club tags), *Mariah Carey* mapping to `Rock`, or a 2020 *Queen* catalog entry reflecting secondary tags. Multi-genre albums split their rank weight equally ($w_i / k$) across matched macro-genres.

---

## Running Locally

All interactive visualizations (`*.html`) are self-contained and require no local server—simply open any `.html` file in a modern browser. To regenerate the plots from `billboard_200_enriched.csv`:

```bash
pip install pandas numpy
python scripts/plot3_release_year_slider.py
python scripts/plot4_main_genres.py
python scripts/plot5_top200_beeswarm.py
```