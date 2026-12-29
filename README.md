<div align="center">

# Netflix Catalogue Analytics

**What people watched from 2025 to June 2026, plus a catalogue explorer and recommender**

### [🚀 Open the live dashboard](https://netflix-data-analysis-yrbmdqyfmhwugcfy7ugfuf.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

<img src="dashboard-preview.png" alt="Dashboard showing the most viewed films and TV seasons for January to June 2026" width="800">

</div>

---

## Overview

An interactive dashboard built on two datasets, analysed separately:

| Section | Data | Period |
|---|---|---|
| Viewing | Netflix *What We Watched* engagement reports | January 2025 to June 2026 |
| Catalogue | `netflix_titles.csv`, 8,807 titles | Titles added up to September 2021 |

The viewing reports have no country, cast, director or genre columns, so the two are not merged.

## Features

**Viewing**

- Top 10 films and TV seasons for each half-year
- Hours watched over time and staying power across reports
- How concentrated viewing is
- Title tracker and searchable explorer with CSV download

**Catalogue**

- Filters by type, release year, country and genre
- Trends, world map, genres, ratings, directors and actors
- Similar-title recommendations using TF-IDF and cosine similarity

## Key findings

**Viewing, January 2025 to June 2026**

| | Jan–Jun 2025 | Jul–Dec 2025 | Jan–Jun 2026 |
|---|---:|---:|---:|
| Hours watched (billions) | 95.2 | 96.2 | 97.7 |
| Share of views going to the top 10% of titles | 65% | 64% | 62% |

- The most viewed films and TV seasons of January to June 2026 include **War Machine (147M views)** and **His & Hers (104M views)**.
- **KPop Demon Hunters** has the most views across the three reports, about 649M.
- TV accounts for roughly **three quarters** of hours watched.

**Catalogue, to September 2021**

- **Movies make up 70%** of titles, with a median running time of 98 minutes.
- **The United States (3,690), India (1,046) and the United Kingdom (806)** appear most often.
- **67% of TV shows** have only one season.

## Data cleaning

- Moved running times that were stored in the rating column.
- Split comma-separated countries, genres, directors and cast before counting.
- Labelled missing directors, cast, countries and ratings as unknown.
- Removed footnote rows from the viewing reports and marked the combined "Other" totals.
- Kept different titles with the same name apart, using release date.

## Run locally

```bash
git clone https://github.com/Ojas4git/Netflix-Data-Analysis.git
cd Netflix-Data-Analysis
pip install -r requirements.txt
streamlit run app.py
```

## Adding a new report

Download the next report from [Netflix](https://about.netflix.com/news/what-we-watched-the-first-half-of-2026) into a `reports/` folder together with the earlier ones, then run:

```bash
pip install openpyxl
python prepare_data.py reports
```

The dashboard picks up the new half-year. Text that names the date range needs updating by hand.

## Project structure

```text
Netflix-Data-Analysis/
├── .streamlit/
│   └── config.toml
├── app.py
├── viewing.py
├── prepare_data.py
├── netflix_titles.csv
├── netflix_engagement.csv
├── Netflix_Data_Analysis.ipynb
├── requirements.txt
├── dashboard-preview.png
└── README.md
```

## Limitations

- Views are Netflix's own measure: hours watched divided by running time.
- The first half of 2025 omits the combined total for small titles, so comparisons are approximate.
- Recommendations are based on text similarity and have not been evaluated with user data.
- This is an independent educational project, not affiliated with Netflix.

## Data source

Viewing figures come from Netflix's *What We Watched* engagement reports ([Jan–Jun 2025](https://about.netflix.com/news/what-we-watched-the-first-half-of-2025), [Jul–Dec 2025](https://about.netflix.com/en/news/what-we-watched-the-second-half-of-2025), [Jan–Jun 2026](https://about.netflix.com/news/what-we-watched-the-first-half-of-2026)). The figures belong to Netflix.

## Author

**Ojas Savkar**
[GitHub](https://github.com/Ojas4git)
