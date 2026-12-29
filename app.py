import html

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

import viewing

st.set_page_config(page_title="StreamScope · Netflix Analytics", page_icon="🎬", layout="wide")

CORAL, VIOLET, TEAL, GRID = "#FF5A5F", "#8B5CF6", "#2DD4BF", "rgba(190,180,220,.13)"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
AUDIENCE = {"TV-Y": "Kids", "TV-Y7": "Kids", "TV-Y7-FV": "Kids", "G": "Kids", "TV-G": "Kids",
            "PG": "Family", "TV-PG": "Family", "PG-13": "Teens", "TV-14": "Teens",
            "R": "Adults", "TV-MA": "Adults", "NC-17": "Adults"}

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background:
  radial-gradient(circle at 8% 0%, rgba(255,90,95,.24), transparent 36%),
  radial-gradient(circle at 92% 10%, rgba(139,92,246,.26), transparent 38%),
  radial-gradient(rgba(220,210,255,.09) 1px, transparent 1px) 0 0/28px 28px,
  #0C0A14;}
[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1220px; padding-top: 3rem;}
.hero {padding: .5rem 0 1.4rem;}
.pill {display: inline-block; padding: .3rem .9rem; border-radius: 99px; font-size: .78rem; color: #FECDCF;
       border: 1px solid rgba(255,90,95,.45); background: rgba(255,90,95,.10);}
.hero h1 {font-size: clamp(2.1rem, 5.5vw, 3.6rem); line-height: 1.12; margin: .9rem 0 .5rem; color: #fff;}
.hero h1 .grad {font-style: normal; background: linear-gradient(90deg, #FF5A5F, #8B5CF6, #2DD4BF);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
.hero p {color: #B3ADC9; max-width: 660px; margin: 0;}
.grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: .8rem; margin: .5rem 0 1.2rem;}
.card {background: rgba(24,20,38,.85); border: 1px solid rgba(190,180,220,.18); border-radius: 16px; padding: 1rem 1.1rem;}
.card small {color: #B3ADC9; text-transform: uppercase; letter-spacing: .08em; font-size: .68rem;}
.card b {display: block; font-size: 1.8rem; color: #fff;}
.card span {color: #B3ADC9; font-size: .82rem;}
.title-card {background: rgba(24,20,38,.88); border: 1px solid rgba(190,180,220,.18); border-radius: 16px;
             padding: 1.1rem; transition: transform .2s, border-color .2s;}
.title-card:hover {transform: translateY(-4px); border-color: #FF5A5F;}
.title-card b {display: block; color: #fff; font-size: 1.05rem;}
.title-card em {color: #5EEAD4; font-style: normal; font-size: .78rem;}
.title-card p {color: #B3ADC9; font-size: .85rem; margin: .5rem 0 0;}
.footer {text-align: center; color: #8E88A8; font-size: .85rem; padding-top: 2.5rem;}
.footer a {color: #FDA4A7;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_csv("netflix_titles.csv")
    # A few rows have the running time stored in the rating column
    misplaced = df["rating"].str.contains("min", na=False)
    df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
    df.loc[misplaced, "rating"] = np.nan
    for col in ["director", "cast", "country", "rating"]:
        df[col] = df[col].fillna("Unknown")
    added = pd.to_datetime(df["date_added"].str.strip(), format="%B %d, %Y", errors="coerce")
    df["year_added"], df["month_added"] = added.dt.year, added.dt.month
    df["length"] = pd.to_numeric(df["duration"].str.extract(r"(\d+)")[0])
    df["audience"] = df["rating"].map(AUDIENCE).fillna("Unrated")
    return df


@st.cache_resource(show_spinner="Building the recommender...")
def similarity_model():
    df = load_data()
    names = lambda col: df[col].replace("Unknown", "").str.replace(" ", "", regex=False).str.replace(",", " ")
    text = (df["description"] + " " + (names("listed_in") + " ") * 2 + names("director") + " " + names("cast"))
    return TfidfVectorizer(stop_words="english", min_df=2).fit_transform(text)


def people(frame, column):
    """One row per name for comma separated columns."""
    values = frame[column].str.split(",").explode().str.strip()
    return values[(values != "Unknown") & (values != "")]


def style(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F2EFF8"),
                      legend=dict(orientation="h", y=1.12))
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def ranking(values, colour):
    top = values.value_counts().head(10).iloc[::-1]
    style(go.Figure(go.Bar(x=top.values, y=top.index, orientation="h", marker_color=colour)))


def cards(items):
    body = "".join(f'<div class="card"><small>{a}</small><b>{b}</b><span>{c}</span></div>' for a, b, c in items)
    st.markdown(f'<div class="grid">{body}</div>', unsafe_allow_html=True)


st.markdown("""
<div class="hero">
  <div class="pill">● Viewing data to June 2026 · Content-based recommendations</div>
  <h1>Inside <em class="grad">Netflix</em></h1>
  <p>What people watched from January 2025 to June 2026, plus a catalogue explorer and recommender
     for titles added up to September 2021.</p>
</div>
""", unsafe_allow_html=True)

WATCHING, CATALOGUE = "📺 Viewing · 2025 to Jun 2026", "📚 Catalogue · to Sep 2021"
section = st.segmented_control("Section", [WATCHING, CATALOGUE], default=WATCHING,
                               label_visibility="collapsed") or WATCHING


def footer():
    st.markdown('<div class="footer">Built by <b>Ojas Savkar</b> · '
                '<a href="https://github.com/Ojas4git/Netflix-Data-Analysis">Source on GitHub</a><br>'
                'Viewing figures: Netflix, <i>What We Watched</i> engagement reports. '
                'Independent educational project, not affiliated with Netflix.</div>', unsafe_allow_html=True)


if section == WATCHING:
    viewing.render(style, cards)
    footer()
    st.stop()

data = load_data()

with st.sidebar:
    st.header("🎬 Filters")
    types = st.multiselect("Type", ["Movie", "TV Show"], ["Movie", "TV Show"])
    years = st.slider("Release year", int(data["release_year"].min()), int(data["release_year"].max()),
                      (int(data["release_year"].min()), int(data["release_year"].max())))
    countries = st.multiselect("Country", sorted(people(data, "country").unique()))
    genres = st.multiselect("Genre", sorted(people(data, "listed_in").unique()))
    st.caption("Filters apply to every tab except recommendations.")

view = data[data["type"].isin(types) & data["release_year"].between(*years)]
for column, chosen in [("country", countries), ("listed_in", genres)]:
    if chosen:
        matches = people(view, column)
        view = view[view.index.isin(matches[matches.isin(chosen)].index)]

overview, world, content, creators, recommend, explore = st.tabs(
    ["📈 Overview", "🌍 Countries", "🎭 Content", "🎥 Creators", "✨ Recommendations", "🔎 Explorer"])

empty = view.empty
if empty:
    st.warning("No titles match these filters.")

with overview:
    if not empty:
        movie_share = (view["type"] == "Movie").mean()
        movie_minutes = view.loc[view["type"] == "Movie", "length"].median()
        cards([("Titles", f"{len(view):,}", f"of {len(data):,}"),
               ("Movies", f"{movie_share:.0%}", f"{(view['type'] == 'Movie').sum():,} titles"),
               ("Countries", f"{people(view, 'country').nunique()}", "with at least one title"),
               ("Median movie", f"{movie_minutes:.0f} min" if pd.notna(movie_minutes) else "n/a", "running time")])
        yearly = view.dropna(subset=["year_added"]).groupby(["year_added", "type"]).size().unstack(fill_value=0)
        st.subheader("Titles added per year")
        fig = go.Figure([go.Bar(x=yearly.index, y=yearly[t], name=t, marker_color=c)
                         for t, c in [("Movie", CORAL), ("TV Show", VIOLET)] if t in yearly])
        fig.update_layout(barmode="stack")
        style(fig)
        st.caption("2021 is a partial year, so it should not be read as a decline.")
        st.subheader("When are titles added?")
        calendar = view[view["year_added"] >= 2016].pivot_table(index="year_added", columns="month_added",
                                                              values="show_id", aggfunc="count")
        if not calendar.empty:
            heat = go.Figure(go.Heatmap(z=calendar.values, x=[MONTHS[int(m) - 1] for m in calendar.columns],
                                        y=[str(int(y)) for y in calendar.index],
                                        colorscale=["#181426", "#6D28D9", "#FF5A5F", "#FDBA74"]))
            heat.update_yaxes(autorange="reversed")
            style(heat, 320)

with world:
    if not empty:
        by_country = people(view, "country").value_counts()
        st.subheader("Where titles come from")
        fig = go.Figure(go.Choropleth(locations=by_country.index, locationmode="country names",
                                      z=np.log10(by_country.values), customdata=by_country.values,
                                      hovertemplate="%{location}: %{customdata} titles<extra></extra>",
                                      colorscale=["#2E1F55", "#8B5CF6", "#FF5A5F", "#FDE68A"], showscale=False))
        fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False, showland=True, landcolor="#1D1830",
                        showcoastlines=False, projection_type="natural earth")
        style(fig, 460)
        left, right = st.columns(2)
        with left:
            st.subheader("Top 10 countries")
            ranking(people(view, "country"), CORAL)
        with right:
            st.subheader("Audience mix of the top countries")
            exploded = view.assign(country=view["country"].str.split(",")).explode("country")
            exploded["country"] = exploded["country"].str.strip()
            top = by_country.head(8).index
            mix = pd.crosstab(exploded["country"], exploded["audience"], normalize="index").reindex(top)
            fig = go.Figure([go.Bar(y=mix.index, x=mix[a] * 100, name=a, orientation="h", marker_color=c)
                             for a, c in [("Kids", TEAL), ("Family", "#60A5FA"), ("Teens", VIOLET),
                                          ("Adults", CORAL), ("Unrated", "#6B7280")] if a in mix])
            fig.update_layout(barmode="stack")
            fig.update_yaxes(autorange="reversed")
            style(fig)

with content:
    if not empty:
        left, right = st.columns(2)
        with left:
            st.subheader("Top genres")
            ranking(people(view, "listed_in"), VIOLET)
        with right:
            st.subheader("Ratings")
            ratings = view["rating"].value_counts().head(8)
            style(go.Figure(go.Pie(labels=ratings.index, values=ratings.values, hole=.6)))
        left, right = st.columns(2)
        with left:
            st.subheader("Movie running time")
            style(go.Figure(go.Histogram(x=view.loc[view["type"] == "Movie", "length"], nbinsx=40,
                                         marker_color=CORAL)))
        with right:
            st.subheader("Seasons per TV show")
            seasons = view.loc[view["type"] == "TV Show", "length"].value_counts().sort_index()
            style(go.Figure(go.Bar(x=seasons.index, y=seasons.values, marker_color=TEAL)))

with creators:
    if not empty:
        left, right = st.columns(2)
        with left:
            st.subheader("Most frequent directors")
            ranking(people(view, "director"), CORAL)
        with right:
            st.subheader("Most frequent actors")
            ranking(people(view, "cast"), TEAL)
        st.caption("Director is missing for many titles, especially TV shows.")

with recommend:
    st.subheader("Find something similar")
    labels = data["title"] + " (" + data["release_year"].astype(str) + ", " + data["type"] + ")"
    default = int(data.index[data["title"] == "Stranger Things"][0]) if (data["title"] == "Stranger Things").any() else 0
    left, right = st.columns([3, 1])
    pick = left.selectbox("Pick a title you like", data.index, index=default, format_func=labels.get)
    same_type = right.toggle("Same type only", value=True)
    matrix = similarity_model()
    scores = pd.Series(linear_kernel(matrix[pick], matrix)[0], index=data.index).drop(pick)
    if same_type:
        scores = scores[data.loc[scores.index, "type"] == data.at[pick, "type"]]
    body = ""
    for i, score in scores.nlargest(6).items():
        row = data.loc[i]
        body += (f'<div class="title-card"><em>{score:.0%} similarity · {html.escape(str(row["duration"]))}</em>'
                 f'<b>{html.escape(row["title"])} ({row["release_year"]})</b>'
                 f'<em>{html.escape(row["listed_in"])}</em><p>{html.escape(row["description"])}</p></div>')
    st.markdown(f'<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">{body}</div>',
                unsafe_allow_html=True)
    st.caption("TF-IDF on description, genres, director and cast, compared with cosine similarity.")

with explore:
    search = st.text_input("Search titles, cast or description")
    table = view
    if search:
        hit = (view[["title", "cast", "description"]]
               .apply(lambda col: col.str.contains(search, case=False, regex=False, na=False)).any(axis=1))
        table = view[hit]
    columns = ["title", "type", "release_year", "rating", "duration", "country", "listed_in", "director"]
    st.write(f"**{len(table):,}** titles")
    st.dataframe(table[columns], width="stretch", hide_index=True, height=420)
    st.download_button("⬇️ Download these results", table[columns].to_csv(index=False),
                       "netflix_filtered.csv", "text/csv")

footer()
