<p align="center">
  <img src="docs/images/banner.jpg" alt="planet-hunt: 23 new transiting-planet candidates from 42,661 stars observed by NASA's TESS" width="100%">
</p>

<p align="center">
  <a href="paper/paper.pdf"><b>Read the paper (PDF)</b></a> ·
  <a href="#top-candidates">Top candidates</a> ·
  <a href="#tic-141423461-a-170-day-orbit">TIC 141423461</a> ·
  <a href="#how-the-search-works">How it works</a> ·
  <a href="#reproduce-it">Reproduce it</a>
</p>

An independent, end-to-end search of NASA **TESS** full-frame-image light curves for transiting planets that the mission's own pipelines have not flagged. I searched **42,661 dwarf stars** within 12° of the ecliptic poles, where TESS has watched the same stars for years, and vetted 3,549 strong signals down to **25 candidates, 23 of them previously unreported**:

- **20 periodic candidates**, mostly sub-Neptunes and Neptunes (2.4–5.2 Earth radii) on 11–37-day orbits;
- **5 single- and long-period candidates**, including **TIC 141423461**, caught transiting three times with a **169.84-day** period.

Two of the periodic candidates, TIC 199632879 and TIC 229451673, were found independently by the COUNTESS search of the northern continuous viewing zone ([Hotnisky et al. 2026](https://arxiv.org/abs/2606.13789)), published while this search was running. The other 23 do not appear in the NASA Exoplanet Archive, ExoFOP-TESS, twelve published candidate, eclipsing-binary and variable-star catalogues, or three recent full-frame-image searches (checked December 2026).

> [!IMPORTANT]
> These are **candidates**, not confirmed planets. Each is a photometric signal that passed every test I could run on TESS data alone. Ground-based photometry, high-resolution imaging and spectroscopy are needed to rule out eclipsing binaries and blends before any can be called a planet.

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/images/tess.jpg" alt="Rendered TESS spacecraft in space" width="100%"><br><sub>TESS's four cameras image a 24°×96° strip of sky at once <i>(rendering)</i></sub></td>
    <td align="center" width="33%"><img src="docs/images/transit.gif" alt="Animated transit with the star's brightness dipping" width="100%"><br><sub>A planet crossing its star dims it slightly; that dip is what the search looks for <i>(illustration)</i></sub></td>
    <td align="center" width="33%"><img src="docs/images/planet.jpg" alt="Artist's impression of a warm giant planet" width="100%"><br><sub>What TIC 141423461's companion might look like, if it is a planet <i>(artist's impression)</i></sub></td>
  </tr>
</table>

## Top candidates

The eight strongest periodic candidates. Each has a flat-bottomed transit with S/N ≥ 15, seen in independent observing seasons. Each also has a transit duration that fits its star, matching odd and even transits, no secondary eclipse, and a dimming that difference imaging places on the target. TIC numbers link to ExoFOP.

| TIC | Period (d) | Radius (R⊕) | Depth (ppm) | Duration (h) | Transits | TESS mag | Star |
|---|---:|---:|---:|---:|---:|---:|---|
| [38680704](https://exofop.ipac.caltech.edu/tess/target.php?id=38680704) | 26.170 | 3.0 | 422 | 6.4 | 31 | 10.84 | 6366 K, 1.44 R☉ |
| [149600256](https://exofop.ipac.caltech.edu/tess/target.php?id=149600256) | 11.501 | 2.9 | 667 | 4.7 | 49 | 11.94 | 5907 K, 1.13 R☉ |
| [230112049](https://exofop.ipac.caltech.edu/tess/target.php?id=230112049) | 37.042 | 3.6 | 1022 | 6.5 | 20 | 12.06 | 5968 K, 1.12 R☉ |
| [350584067](https://exofop.ipac.caltech.edu/tess/target.php?id=350584067) | 11.223 | 4.1 | 542 | 3.3 | 54 | 11.41 | 6197 K, 1.55 R☉ |
| [309616710](https://exofop.ipac.caltech.edu/tess/target.php?id=309616710) | 21.688 | 2.7 | 789 | 4.9 | 31 | 11.63 | 5326 K, 0.86 R☉ |
| [350861890](https://exofop.ipac.caltech.edu/tess/target.php?id=350861890) | 16.570 | 2.6 | 808 | 4.4 | 37 | 11.57 | 5279 K, 0.82 R☉ |
| [30194759](https://exofop.ipac.caltech.edu/tess/target.php?id=30194759) | 13.947 | 3.2 | 1854 | 3.2 | 26 | 12.25 | 4069 K, 0.70 R☉ |
| [29778632](https://exofop.ipac.caltech.edu/tess/target.php?id=29778632) | 25.630 | 5.2 | 1046 | 8.0 | 32 | 11.69 | 5740 K, 1.37 R☉ |

Radii assume the TIC stellar radius and no light from unresolved companions. For TIC 30194759, a faint star 2.9″ away cannot yet be excluded as the source.

<p align="center">
  <img src="docs/images/folds.png" alt="Phase-folded TESS light curves of the eight strongest candidates with transit-model fits" width="90%"><br>
  <sub>Phase-folded TESS light curves of the eight strongest candidates. Black points are binned data; blue lines are limb-darkened transit fits.</sub>
</p>

<details>
<summary><b>The other 12 periodic candidates</b> (weaker or with caveats)</summary>

| TIC | Period (d) | Radius (R⊕) | Depth (ppm) | TESS mag | Caveat |
|---|---:|---:|---:|---:|---|
| [55525184](https://exofop.ipac.caltech.edu/tess/target.php?id=55525184) | 11.573 | 2.8 | 918 | 12.61 | |
| [353872746](https://exofop.ipac.caltech.edu/tess/target.php?id=353872746) | 12.177 | 5.0 | 702 | 11.06 | duration off for the star; possible binary host (Gaia RUWE 2.45) |
| [235685318](https://exofop.ipac.caltech.edu/tess/target.php?id=235685318) | 13.020 | 2.9 | 443 | 10.88 | grazing; duration off for the star |
| [350143656](https://exofop.ipac.caltech.edu/tess/target.php?id=350143656) | 16.851 | 2.5 | 943 | 12.17 | |
| [142145170](https://exofop.ipac.caltech.edu/tess/target.php?id=142145170) | 17.101 | 2.8 | 756 | 11.82 | duration off for the star |
| [229688275](https://exofop.ipac.caltech.edu/tess/target.php?id=229688275) | 17.314 | 2.4 | 1126 | 12.40 | source position not measured |
| [140969122](https://exofop.ipac.caltech.edu/tess/target.php?id=140969122) | 20.420 | 2.5 | 626 | 11.55 | crowded field (towards the LMC) |
| [140969780](https://exofop.ipac.caltech.edu/tess/target.php?id=140969780) | 23.321 | 3.3 | 1281 | 12.53 | crowded field (towards the LMC) |
| [375056681](https://exofop.ipac.caltech.edu/tess/target.php?id=375056681) | 23.844 | 10.4 | 3633 | 12.20 | grazing; size poorly constrained |
| [199632879](https://exofop.ipac.caltech.edu/tess/target.php?id=199632879) | 25.802 | 3.5 | 1689 | 12.69 | duration off for the star; spotted, rotating star; also found by [COUNTESS](https://arxiv.org/abs/2606.13789) |
| [373596086](https://exofop.ipac.caltech.edu/tess/target.php?id=373596086) | 29.164 | 2.7 | 622 | 11.52 | crowded field (towards the LMC) |
| [229451673](https://exofop.ipac.caltech.edu/tess/target.php?id=229451673) | 29.357 | 11.7 | 2294 | 11.56 | grazing; size poorly constrained; also found by [COUNTESS](https://arxiv.org/abs/2606.13789) |

Full parameters, including uncertainties, are in [`paper/supplementary/table3_periodic_candidates.csv`](paper/supplementary/table3_periodic_candidates.csv).
</details>

<details>
<summary><b>The 5 single- and long-period candidates</b></summary>

| TIC | Transit times (BTJD) | Depth | Duration (h) | Radius (R⊕) | Notes |
|---|---|---:|---:|---:|---|
| [141423461](https://exofop.ipac.caltech.edu/tess/target.php?id=141423461) | 1428.26, 2107.62, 2277.45 | 1.28% | 8–9 | ≈19–20 | three transits; P = 169.84 d |
| [38760164](https://exofop.ipac.caltech.edu/tess/target.php?id=38760164) | 1510.43 | 1.50% | 5 | ≈10 | flat-bottomed; spotted star |
| [229760291](https://exofop.ipac.caltech.edu/tess/target.php?id=229760291) | 1918.14 | 0.67% | 4 | ≈7.7 | V-shaped (eclipsing binary possible) |
| [141680417](https://exofop.ipac.caltech.edu/tess/target.php?id=141680417) | 1539.20 | 0.46% | 3 | ≈12 | weak (S/N 9.7) |
| [350520028](https://exofop.ipac.caltech.edu/tess/target.php?id=350520028) | 1400.16 | 0.31% | 9 | ≈6.4 | weak (S/N 9.6) |

BTJD = BJD − 2457000. Machine-readable: [`paper/supplementary/table4_single_transit_candidates.csv`](paper/supplementary/table4_single_transit_candidates.csv).
</details>

## TIC 141423461: a 170-day orbit

<img src="docs/images/tic141423461_transits.png" alt="Three real TESS transits of TIC 141423461 in 2018, 2020 and 2021" width="40%" align="right">

TESS caught this Sun-like star (6,070 K, 1.6 R☉) dimming by 1.3 per cent for about 9 hours on three occasions: in November 2018, September 2020 and March 2021. The transits have the same depth and the same flat-bottomed shape. The gaps between them, 679 and 170 days, are exactly 4 : 1, so the companion orbits every **169.84 days**. Every shorter period that fits would have produced transits TESS should have seen, and it saw none.

At about 1.7 Jupiter radii the companion is large for a planet on such an orbit, so it could also be a very low-mass star. Radial velocities will tell: a Jupiter-mass planet would move the star by about 34 m/s, a small star by kilometres per second. If it is a planet, it is a warm giant at about 0.6 AU, near 200 °C.

**Predicted next transits** (from [`scripts/ephemeris_141423461.py`](scripts/ephemeris_141423461.py), assuming no timing variations):

| | BTJD | UTC |
|---|---|---|
| Next transit | 4485.302 ± 0.014 | **2027 March 20, 19:13** (± 20 min) |
| The one after | 4655.137 ± 0.015 | **2027 September 6, 15:16** (± 22 min) |

<br clear="right"/>

## How the search works

```mermaid
flowchart TD
    A["4,044,338 stars with TESS-SPOC<br/>full-frame-image light curves"] --> B["80,228 within 12° of an ecliptic pole,<br/>with 12+ sectors of data"]
    B --> C["79,233 not already a TOI, CTOI,<br/>known planet host or TESS eclipsing binary"]
    C --> D["<b>42,661 dwarf stars searched</b><br/>T = 7–13.5"]
    D --> E["Search: single-transit box filter<br/>+ box-least-squares per observing season"]
    E --> F["<b>3,549 strong signals</b><br/>after removing systematics shared by many stars"]
    F --> G["61 signals pass automated vetting<br/>(odd/even, secondary eclipse, centroids, shape, ...)"]
    G --> H["Visual inspection, difference imaging,<br/>catalogue checks and transit fits"]
    H --> I["<b>25 candidates</b><br/>20 periodic + 5 single/long-period<br/>23 previously unreported"]
```

1. **Detrend** each light curve with a 1.5-day running median, which removes stellar variability but keeps transits up to about 13 hours long.
2. **Search** for single transit-like dips with box filters of 1–13 hours, and for periodic signals of 1–40 days with box-least-squares. Each observing season is searched separately, so a real planet must show up independently in several of them.
3. **Remove systematics** that hit many stars at once: spacecraft momentum dumps, scattered light, and periods shared by unrelated stars.
4. **Vet automatically.** Reject signals with centroid shifts, background jumps, unequal odd and even depths, secondary eclipses, wavy baselines, durations too long for the star or sizes too big for a planet.
5. **Vet by hand.** Inspect every survivor, locate the dimming with difference images from TESS pixel cutouts, cross-match nearby variable stars and known signals, and fit a limb-darkened transit model. The fit includes a stellar-density test that catches blends.
6. **Check the literature** for every candidate: the NASA Exoplanet Archive, ExoFOP-TESS, twelve VizieR catalogues and two recent full-frame-image searches.

<p align="center">
  <img src="docs/images/radius_period.png" alt="Radius versus orbital period for the candidates" width="45%">
  <img src="docs/images/injection.png" alt="Injection-recovery completeness versus planet radius" width="45%"><br>
  <sub><b>Left:</b> sizes and periods of the candidates. <b>Right:</b> injection–recovery tests. The search recovers ~70% of periodic signals from planets smaller than 4 R⊕ and ~90% of larger ones.</sub>
</p>

As an end-to-end check, the pipeline recovers the known planet TOI-700 c (P = 16.051 d) from the same data.

## Reproduce it

```bash
git clone <this repository> && cd planet-hunt
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
```

Each pipeline step is a module that can be run on its own and resumes where it left off:

```bash
python -m planethunt.catalogs          # TOIs, CTOIs, confirmed planets, TESS EBs  -> data/raw/catalogs
python -m planethunt.targets           # stars near the ecliptic poles, 12+ sectors, not already known, dwarfs
python -m planethunt.run --workers 4   # fetch TESS-SPOC FFI light curves and search every star
python -m planethunt.vet               # systematics filters + light-curve vetting -> candidates/candidates.csv
python -m planethunt.crosscheck        # known signals and variables nearby, Gaia neighbours
python -m planethunt.plots             # diagnostic plots -> candidates/plots/
python -m planethunt.inject --kind periodic   # injection-recovery tests (also --kind single)
```

Follow-up analysis and the paper:

```bash
python scripts/closer_look.py <TIC ...>          # transit fits, stellar-density test, odd/even, secondary search
python scripts/diffcen.py <dir> ra dec P t0 dur_h # difference-image centroids from TESSCut cubes
python scripts/litcheck.py <TIC ...>             # literature and catalogue check
python scripts/ephemeris_141423461.py            # ephemeris and predicted transits for TIC 141423461
python paper/make_figures.py && python paper/make_tables.py
cd paper && pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
```

A full run downloads light curves for about 42,000 stars from MAST and takes many CPU-hours. Downloads and derived tables go to `data/`, which is not tracked.

## Repository layout

| Path | Contents |
|---|---|
| [`src/planethunt/`](src/planethunt) | The search pipeline: target selection, light curves, search, vetting, cross-checks, injection tests |
| [`scripts/`](scripts) | Follow-up tools: transit fits, difference imaging, literature checks, ephemeris |
| [`candidates/`](candidates) | Search results: all vetted signals, manual-vetting verdicts, investigation notes, diagnostic plots |
| [`paper/`](paper) | The paper ([PDF](paper/paper.pdf)), its LaTeX source, figures and supplementary tables |
| [`reel/`](reel) | Blender and Manim scripts for the animations (TESS, transit, artist's impression, data scenes) |
| [`docs/`](docs) | README images and the script that builds them |

## Paper

J. Singh (2026), *Twenty-three previously unreported transiting planet candidates from a search of 42 661 dwarf stars near the TESS continuous viewing zones*, preprint. [PDF](paper/paper.pdf) · [citation](CITATION.cff)

## Acknowledgements

This project uses data from the NASA **TESS** mission, obtained from the Mikulski Archive for Space Telescopes (MAST), and TESS-SPOC light curves produced by the Science Processing Operations Center. It also uses the NASA Exoplanet Archive, ExoFOP-TESS, ESA **Gaia** DR3, VizieR (CDS) and the AAVSO International Variable Star Index. Thanks to the developers of astropy, astroquery, numpy, scipy, pandas, matplotlib, astrocut, Blender and Manim.

The analysis code and the paper were developed with the help of Claude, an AI model by Anthropic. All results were checked by the author, who is responsible for them.

The spacecraft, transit and planet images are renderings and artist's impressions, not observations. Only the light-curve plots show real data.

## License

Code: [MIT](LICENSE). Paper text and figures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
