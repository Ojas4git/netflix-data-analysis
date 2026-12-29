"""Viewing section: Netflix's "What We Watched" reports, January 2025 to June 2026."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

CORAL, VIOLET, TEAL = "#FF5A5F", "#8B5CF6", "#2DD4BF"
NAMES = {"2025 H1": "Jan–Jun 2025", "2025 H2": "Jul–Dec 2025", "2026 H1": "Jan–Jun 2026"}


@st.cache_data
def load_engagement():
    df = pd.read_csv("netflix_engagement.csv")
    # Different titles can share a name (there are two films called "War Machine"), so
    # add the release year, or the type, wherever the name alone is ambiguous.
    real = df[~df["other"]]
    versions = real.assign(date=real["release_date"].fillna("")).groupby("title")[["type", "date"]].nunique()
    shared = df["title"].isin(versions.index[(versions > 1).any(axis=1)]) & ~df["other"]
    year = df["release_date"].str[:4].fillna("undated")
    df["name"] = df["title"].where(~shared, df["title"] + " (" + df["type"] + ", " + year + ")")
    return df


def label(period):
    return NAMES.get(period, period)


def render(style, cards):
    everything = load_engagement()
    titles = everything[~everything["other"]]  # the "Other" rows are totals, not titles
    periods = sorted(titles["period"].unique())

    top, trends, spread, tracker, explore = st.tabs(
        ["🏆 Top titles", "📈 Trends", "🎯 Concentration", "🔁 Title tracker", "🔎 Explorer"])

    with top:
        period = st.radio("Half-year", periods, index=len(periods) - 1, format_func=label, horizontal=True)
        half = titles[titles["period"] == period]
        hours = everything.loc[everything["period"] == period, "hours"].sum()
        start = pd.Timestamp(f"{period[:4]}-{'01' if period.endswith('H1') else '07'}-01")
        new = pd.to_datetime(half["release_date"]) >= start
        cards([("Hours watched", f"{hours / 1e9:.1f}bn", label(period)),
               ("Titles listed", f"{len(half):,}", "films and TV seasons"),
               ("Most viewed", f"{half['views'].max() / 1e6:.0f}M", half.loc[half["views"].idxmax(), "title"]),
               ("New releases", f"{half.loc[new, 'hours'].sum() / half['hours'].sum():.0%}",
                "of listed hours: released in this half")])
        for column, kind, colour in zip(st.columns(2), ["Movie", "TV Show"], [CORAL, VIOLET]):
            with column:
                st.subheader(f"Top 10 {'films' if kind == 'Movie' else 'TV seasons'}")
                best = half[half["type"] == kind].nlargest(10, "views").iloc[::-1]
                short = [t.split(" // ")[0] for t in best["title"]]
                short = [t if len(t) <= 34 else t[:33] + "…" for t in short]
                fig = go.Figure(go.Bar(x=best["views"] / 1e6, y=short, orientation="h", marker_color=colour,
                                       customdata=best["title"],
                                       hovertemplate="%{customdata}: %{x:.1f}M views<extra></extra>"))
                fig.update_xaxes(title="Views (millions)")
                style(fig, 420)
        st.caption("Netflix defines views as hours watched divided by running time.")

    with trends:
        st.subheader("Hours watched per half-year")
        by_type = everything.groupby(["period", "type"])["hours"].sum().unstack() / 1e9
        fig = go.Figure([go.Bar(x=[label(p) for p in by_type.index], y=by_type[k], name=k, marker_color=c,
                                text=by_type[k].round(1), textposition="inside")
                         for k, c in [("Movie", CORAL), ("TV Show", VIOLET)]])
        fig.update_layout(barmode="stack")
        fig.update_yaxes(title="Billion hours")
        style(fig)
        st.caption("Jan–Jun 2025 leaves out titles under the reporting minimum; later reports include them "
                   "as one total, so compare small changes with care.")

        st.subheader("Staying power: most viewed across all three half-years")
        totals = titles.groupby("name").agg(halves=("period", "nunique"), views=("views", "sum"))
        keep = totals[totals["halves"] == len(periods)].nlargest(10, "views").index
        by_half = titles.groupby(["name", "period"])["views"].sum().unstack().loc[keep].iloc[::-1]
        short = [t.split(" // ")[0] for t in by_half.index]
        fig = go.Figure([go.Bar(y=short, x=by_half[p] / 1e6, name=label(p), orientation="h", marker_color=c)
                         for p, c in zip(periods, [TEAL, VIOLET, CORAL])])
        fig.update_layout(barmode="stack", legend_traceorder="normal")
        fig.update_xaxes(title="Views (millions)")
        style(fig, 440)

    with spread:
        st.subheader("A few titles get most of the views")
        fig = go.Figure()
        stats = []
        for p, c in zip(periods, [TEAL, VIOLET, CORAL]):
            views = titles.loc[titles["period"] == p, "views"].dropna().sort_values(ascending=False).to_numpy()
            share = views.cumsum() / views.sum()
            x = np.arange(1, len(views) + 1) / len(views)
            step = np.unique(np.linspace(0, len(views) - 1, 300).astype(int))
            fig.add_trace(go.Scatter(x=x[step] * 100, y=share[step] * 100, name=label(p), line=dict(color=c, width=3)))
            stats.append((label(p), f"{share[len(views) // 10 - 1]:.0%}", "of views go to the top 10% of titles"))
        cards(stats)
        fig.update_xaxes(title="Share of titles, most viewed first (%)")
        fig.update_yaxes(title="Share of all views (%)")
        style(fig, 420)

    with tracker:
        st.subheader("Follow titles over time")
        options = sorted(titles["name"].unique())
        defaults = [t for t in ["KPop Demon Hunters", "Stranger Things 5", "Adolescence: Limited Series"]
                    if t in options]
        chosen = st.multiselect("Titles", options, default=defaults, max_selections=6)
        if chosen:
            picked = titles[titles["name"].isin(chosen)]
            table = picked.groupby(["name", "period"])["views"].sum().unstack().reindex(columns=periods)
            fig = go.Figure([go.Bar(x=[label(p) for p in periods], y=table.loc[t] / 1e6, name=t.split(" // ")[0],
                                    marker_color=c)
                             for t, c in zip(chosen, [CORAL, VIOLET, TEAL, "#FBBF24", "#60A5FA", "#F472B6"])])
            fig.update_yaxes(title="Views (millions)")
            style(fig, 420)
            st.caption("A missing bar means the title is not listed in that report.")
        else:
            st.info("Pick at least one title.")

    with explore:
        left, right = st.columns([3, 1])
        search = left.text_input("Search titles", key="watch_search")
        choice = right.selectbox("Half-year", ["All"] + periods[::-1],
                                 format_func=lambda p: "All" if p == "All" else label(p))
        table = titles if choice == "All" else titles[titles["period"] == choice]
        if search:
            table = table[table["title"].str.contains(search, case=False, regex=False)]
        columns = ["title", "type", "period", "views", "hours", "release_date", "global"]
        table = table.sort_values("views", ascending=False)[columns]
        st.write(f"**{len(table):,}** rows")
        st.dataframe(table, width="stretch", hide_index=True, height=420)
        st.download_button("⬇️ Download these results", table.to_csv(index=False), "netflix_viewing.csv",
                           "text/csv", key="watch_download")
