# Music Consumption Trends: Spotify & Billboard 200 Visualizations

This is an empirical data-visualization project using publicly accessible data exploring modern music consumption and modern listening behaviour:

1. **Cross-National Artist Supply & Genre Diversity (Plots 1–2):** The first two plots examine the listening audience of artists across countries using global Spotify artist metadata. The data used here was last updated in July of 2025.
2. **Historical Chart Physics & The Catalog Shift (Plots 3–5):** The next three plots track 60+ years of weekly **Billboard 200** data (1963–present) that might reveal some interesting information on modern listening behaviour.

> **Live Interactive Plots (GitHub Pages):**  
> - [Plot 1 — Top-100 Artist Popularity by Country (Spotify)](https://mrcheektwister.github.io/Music/spotify_top100_geomap.html)
> - [Plot 2 — Artist Genre Variety by Country (Spotify)](https://mrcheektwister.github.io/Music/spotify_genre_geomap.html)
> - [Plot 3 — Original Release Year Histogram Slider (Last 20 Years)](https://mrcheektwister.github.io/Music/billboard_200_release_year_slider.html)
> - [Plot 4 — Main Genre Share Over Time (1963–Present)](https://mrcheektwister.github.io/Music/billboard_200_main_genres.html)
> - [Plot 5 — Top 200 Albums Longevity & Dominance Beeswarm](https://mrcheektwister.github.io/Music/billboard_200_top200_beeswarm.html)

---
## Data Sources & Limitations

Plots 1 and 2 are built from the **Anna's Archive Spotify 2025-07 metadata dump** (`artists`, `artist_genres`, and `available_markets` tables), which provided follower counts, 0–100 popularity scores, and raw Spotify micro-genre tags; because Spotify does not store artist nationality, each artist was assigned a country using [MusicBrainz](https://musicbrainz.org) (matching linked Spotify URLs to ISO-3166 country and subdivision codes) and [Wikidata](https://www.wikidata.org) (mapping Spotify IDs via `P1902` to origin, formation, and citizenship properties `P495`, `P740`, and `P27`, plus an unambiguous single-country name fallback) to generate `artists_with_genres_by_country/*.csv`. Plots 3 through 5 use the weekly US Billboard 200 archive (`billboard-200-current.csv` from [utdata/rwd-billboard-data](https://github.com/utdata/rwd-billboard-data), spanning August 1963 to 2026), enriched into `billboard_200_enriched.csv` by cross-referencing **MusicBrainz** (`release-group` first-release dates and community tags), **Wikidata** (`P136` genre statements), **Deezer**, and **Apple iTunes** to recover each album's earliest verified release year (preventing modern remasters from overwriting original debuts, alongside manual fixes for pre-1963 classics) and mapping raw tags into 10 main genres via [UniversalSyntropy/music-genre-taxonomy](https://github.com/UniversalSyntropy/music-genre-taxonomy).

Both datasets come with clear labeling and historical caveats: Spotify largely stopped expanding niche genre tags after 2023—leaving many newer regional and Gen-Z artists with zero genre rows—while existing tags contain near-duplicates (`pop` vs. `pop music`, `hip hop` vs. `hip-hop`) and subgenres that do not always roll up cleanly into parent labels. On the Billboard side, automated lookups leave occasional gaps marked `Unknown` (such as Green Day's *American Idiot* in 2004) as well as isolated misclassifications (like Frank Sinatra under Electronic/Dance, Mariah Carey under Rock, or a 2020 Queen entry), and Billboard's May 1991–December 2009 catalog rule excluded albums older than 18 months from the main chart during that era. Despite using multiple sources, some artists do not have a country matched to them.

---

## Part I: Global Artist Supply & Genre Diversity (Plots 1–2)

### Conceptualizing Spotify Metrics
- **Popularity Score (`0–100`):** Spotify's popularity score is a proprietary, recency-weighted index calculated from recent stream counts relative to the platform's global catalog. Because it is **non-linear** (roughly logarithmic in listener volume), taking a simple arithmetic mean across artists is misleading—a jump from `70` to `85` represents millions more monthly listeners than a jump from `15` to `30`. 
- **Rough Monthly Listener Intuition:** As an empirical rule of thumb on Spotify, a popularity score around `30` corresponds to roughly ~5,000–15,000 monthly listeners (clearing hobbyist/inactive noise), `50` corresponds to ~100k–300k, `70` to ~2M–5M, and `85+` to tens of millions of global monthly listeners.
- **Compositional Thresholds and Ranking:** Artists are filtered according to thresholds such as `popularity >= 30`or `followers_total >= 15,000`. Countries are ranked according to the average popularity of their top 100 artists (for those countries that don't have 100 artists the denominator still remains 100 during averaging).

### Measuring Genre Diversity
- **Gini–Simpson Diversity Index ($1 - \sum p_i^2$):** Measures the probability that two randomly drawn artists (or two follower-weighted listener shares) from a country belong to *different* genres. Values near `0` indicate a monoculture dominated by a single genre; values approaching `1` indicate high stylistic heterogeneity.
- **Effective Number of Genres ($N_{\text{eff}} = \frac{1}{\sum p_i^2}$):** Converts the Gini–Simpson concentration into an intuitive count—representing how many equally sized genres would produce the observed level of concentration.
- **Inaccuracy:** This metric is relatively inaccurate especially because genre labelling methods are limited (and often very inaccurate). Smaller countries also don't have enough artists to infer genre variety with good accuracy. Since there is no single metric (each metric has its own biases) for measuring variety take all results with a grain of salt.

### Key Analytical Finding: Why Hip Hop Leads by Artist Count, Not Listener Share
When comparing raw artist counts against follower- or popularity-weighted shares across countries, **Hip Hop / Rap consistently accounts for a much larger share of total artists than of total listeners**:
1. **Low Barrier to Entry (Supply Side):** Recording a rap track requires minimal vocal training or live instrumentation—a beat, a microphone, and lyrics are enough to publish to Spotify. Pop, Rock, and Electronic production typically carry higher studio, instrumental, or vocal barriers.
2. **Winner-Take-Most Attention (Demand Side):** Because entry is so accessible, the long tail of Hip Hop artists is enormous, diluting average listeners per artist. Meanwhile, listener demand concentrates heavily around global Pop and superstar crossovers.

### Data Limitations & Caveats (Plots 1–2)
- **Post-2023 Tag Freeze (`genre_count == 0`):** Newer Gen-Z and Gen-Alpha breakout artists (for example, Hungarian rap/trap acts such as *Pogány Induló* or *Beton.Hofi*) often don't have genre labels because Spotify largely stopped expanding niche regional micro-tags after laying off its genre-taxonomy team.
- **Fragmented & Redundant Genre Labels:** Platform genre tags suffer from inconsistent granularity and spelling variants—e.g., `pop` vs. `pop music`, `hip hop` vs. `hip-hop`, or compound subgenres like `pop rock` appearing without a parent `pop` therefore these main genres might actually have bigger follower bases. Consider this upon viewing the data.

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
- **Taxonomy & Cross-Tag Collisions:** Multi-genre or legacy crossover credits can trigger unexpected macro-genre assignments under strict rule precedence—such as *Frank Sinatra* mapping to `Electronic / Dance` (via lounge/remix/club tags), *Mariah Carey* mapping to `Rock`, or a 2020 *Queen* catalog entry (and many more) reflecting secondary tags. Multi-genre albums split their rank weight equally ($w_i / k$) across matched macro-genres.

---

## Running Locally

All interactive visualizations (`*.html`) are self-contained and require no local server—simply open any `.html` file in a modern browser. The python codes that were used to create the `.html` files are shared in the project files with the required datasets (`*.csv`) as well. The codes used to create the `.csv` files are not shared as collecting required information from multiple sources was a messy process.

## Short disclaimer

Visualizations were made with Plotly, other technologies used include Python (`pandas`, `numpy`), HTML/CSS/JavaScript. Gemini was heavily used for coding and dataset browsing purposes (I even used it for the documentation) as this is ment to be a small project but I wanted to bring out the best of this visualization project without sacrificing much of my time as I am interested in the topic. **The main purpose of this repository is to share the visualizations as I found them interesting and insightful. The rest of the files are there for reproducibility and to provide some tools for similar projects.** I don't own any of the data.

Take all results with a grain of salt. Collecting data was tedious and since no datasets were comprehensive/flawless the data is faulty in places. Despite this, I spent a good amount of time analyzing the plots to make sure that the majority of the information presented in the interactive plots is accurate enough to support some of the narratives they meant to convey beyond a reasonable doubt.
