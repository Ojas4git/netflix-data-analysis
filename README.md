<div align="center">

# Netflix Catalogue Analytics

**Interactive dashboard and content-based recommender for 8,807 Netflix titles**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

<img src="dashboard-preview.png" alt="Dashboard showing catalogue metrics and titles added per year" width="800">

</div>

---

## Overview

This project explores the Netflix catalogue, covering titles added up to September 2021, and turns the original notebook analysis into an interactive application.

## Features

| Feature | Description |
|---|---|
| Filters | Type, release year, country and genre |
| Trends | Titles added per year and by month |
| Geography | World map, top countries and audience mix |
| Content | Genres, ratings, running time and seasons |
| Creators | Most frequent directors and actors |
| Recommendations | Similar titles using TF-IDF and cosine similarity |
| Explorer | Search and download filtered data |

## Key findings

- **Movies make up 70%** of titles, with a median running time of 98 minutes.
- **The United States (3,690), India (1,046) and the United Kingdom (806)** appear most often. Co-productions count for each country.
- **International Movies, Dramas and Comedies** are the most common genre labels.
- **67% of TV shows** have only one season.
- **Audience mix differs by country:** 56% of India's titles are rated for teens, while 48% of United States titles are rated for adults.
- Titles added peaked in **2019**. The 2021 data is incomplete.

## Data cleaning

- Moved running times that were stored in the rating column.
- Split comma-separated countries, genres, directors and cast before counting.
- Labelled missing directors, cast, countries and ratings as unknown.

## Run locally

```bash
git clone https://github.com/Ojas4git/Netflix-Data-Analysis.git
cd Netflix-Data-Analysis
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```text
Netflix-Data-Analysis/
├── .streamlit/
│   └── config.toml
├── app.py
├── netflix_titles.csv
├── Netflix_Data_Analysis.ipynb
├── requirements.txt
├── dashboard-preview.png
└── README.md
```

## Limitations

- The data describes the catalogue, not viewing figures or popularity.
- Recommendations are based on text similarity and have not been evaluated with user data.
- This is an independent educational project, not affiliated with Netflix.

## Author

**Ojas Savkar**
[GitHub](https://github.com/Ojas4git)
