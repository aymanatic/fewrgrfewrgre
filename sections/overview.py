import streamlit as st
import plotly.express as px
import pandas as pd

from utils.prep import mode_share, ring_share, station_kpis, population_top


def render(stations, population):
    st.title("Overview")
    st.write(
        "Start the journey with the big picture: how the network’s modes stack up, how stations spread from the Paris core "
        "to the edges, and where people actually live. These high-level views hint at the imbalances we’ll investigate next."
    )
    kpis = station_kpis(stations, population)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total stations", f"{kpis['total_stations']}")
    col2.metric("Stations per million residents", f"{kpis['stations_per_million']}")
    col3.metric("Median distance to center (km)", f"{kpis['median_distance_center']:.1f}")
    st.write(
        "Supply is concentrated: most stations cluster near the core, and heavy modes (metro, RER, train) dominate. "
        "Use the charts below to locate the skew and identify which rings and modes drive coverage."
    )

    st.subheader("Who runs the network? (Modal mix)")
    mode_df = mode_share(stations)
    fig_mode = px.bar(
        mode_df,
        x="mode_primary",
        y="count",
        text="count",
        labels={"mode_primary": "Primary mode", "count": "Stations"},
        color="mode_primary",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_mode.update_layout(showlegend=False)
    col_bar, col_pie = st.columns([1.2, 1])
    col_bar.plotly_chart(fig_mode, use_container_width=True)
    pie = px.pie(
        mode_df,
        names="mode_primary",
        values="count",
        color="mode_primary",
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.25,
    )
    pie.update_traces(textposition="inside", textinfo="percent+label")
    col_pie.plotly_chart(pie, use_container_width=True)
    st.write(
        "Modal split: the 995 stations spread across metro (301, ~30%), train (265, ~26.6%), tram (218, ~21.9%), "
        "RER (204, ~20%), and VAL (7). Metro dominates the dense core; train and tram give suburban reach; RER is "
        "structurally vital but spatially sparse; VAL is marginal. Together they form a hybrid network shaping 2025 access."
    )

    st.subheader("How coverage shifts from center to suburbs")
    ring_df = ring_share(stations)
    fig_ring = px.bar(
        ring_df,
        x="ring",
        y="count",
        text="count",
        labels={"ring": "Ring", "count": "Stations"},
        color="ring",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig_ring.update_layout(showlegend=False)
    st.plotly_chart(fig_ring, use_container_width=True)
    pie_ring = px.pie(
        ring_df,
        names="ring",
        values="count",
        color="ring",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        hole=0.25,
    )
    pie_ring.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(pie_ring, use_container_width=True)
    st.write(
        "Center-to-periphery gradient: inner ring (5–15 km) hosts 381 stations (38%), outer ring (>15 km) 361 (36%), "
        "Paris core (<5 km) 253 (25%). The network is not purely central: suburban rings carry many stations, but "
        "service type and density vary, setting up uneven accessibility."
    )

    st.subheader("How far from Paris are the stations?")
    fig_dist = px.histogram(
        stations,
        x="distance_center_km",
        nbins=30,
        labels={"distance_center_km": "Distance to Paris center (km)"},
        color_discrete_sequence=["#0b84a5"],
    )
    st.plotly_chart(fig_dist, use_container_width=True)
    st.write(
        "Distance to center: half of stations lie within 10.6 km; ~30% sit beyond 20 km, with a long tail of outliers. "
        "Dense access near the core contrasts with far-flung nodes that rely on fewer modes and longer travel times."
    )

    st.subheader("Where people live most")
    top_pop = population_top(population, n=12)
    fig_pop = px.bar(
        top_pop,
        x="p21_pop",
        y="libgeo",
        orientation="h",
        labels={"p21_pop": "Population 2021", "libgeo": "Municipality"},
        color="p21_pop",
        color_continuous_scale="Blues",
    )
    fig_pop.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_pop, use_container_width=True)
    st.write(
        "Top municipalities: Paris arrondissements dominate (15th tops ~238k), with large outer cities like Boulogne-Billancourt "
        "and Saint-Denis surpassing 100k. These population peaks must be matched with station-per-capita checks to avoid hidden gaps."
    )

    st.subheader("Population by department (IDF scope)")
    dep_labels = {
        "75": "Paris (75)",
        "77": "Seine-et-Marne (77)",
        "78": "Yvelines (78)",
        "91": "Essonne (91)",
        "92": "Hauts-de-Seine (92)",
        "93": "Seine-Saint-Denis (93)",
        "94": "Val-de-Marne (94)",
        "95": "Val-d'Oise (95)",
    }
    dep_order = ["75", "92", "93", "94", "95", "78", "91", "77"]
    dep_pop = (
        population.groupby("dep_str")["p21_pop"]
        .sum()
        .reset_index()
        .assign(
            departement=lambda d: d["dep_str"].map(dep_labels),
            dep_str_cat=lambda d: pd.Categorical(d["dep_str"], categories=dep_order, ordered=True),
        )
        .sort_values("dep_str_cat")
    )
    fig_dep = px.bar(
        dep_pop,
        x="p21_pop",
        y="departement",
        orientation="h",
        labels={"p21_pop": "Population 2021", "departement": "Department"},
        color="departement",
        color_discrete_sequence=px.colors.qualitative.Set3,
    )
    fig_dep.update_layout(showlegend=False)
    st.plotly_chart(fig_dep, use_container_width=True)
    st.write(
        "Population by department: Paris leads (>2M), 92/93 hover around 1.5M+, then 78/94/77 above 1M, with 95/91 not far behind. "
        "Population is uneven across the region, and so is station density—especially in large territories like 77 where residents per station run high."
    )
    st.write(
        "Overall: modes, rings, and population together show a region with many stations across all rings, but uneven modal diversity "
        "and population loads create the conditions for accessibility gaps—made clearer as we drill into hubs and blind spots."
    )
