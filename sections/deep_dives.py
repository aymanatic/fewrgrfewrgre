import streamlit as st
import pydeck as pdk
import plotly.express as px

from utils.viz import MODE_COLORS, hexagon_layer, station_scatter_layer, idf_outline_layer
from utils.prep import ring_distribution, stations_per_million_by_dept


def _with_colors(df):
    df = df.copy()
    colors = (
        df["mode_primary"]
        .map(MODE_COLORS)
        .apply(lambda c: c if isinstance(c, list) else [120, 120, 120])
    )
    df[["color_r", "color_g", "color_b"]] = list(colors)
    return df


def render(stations, population):
    st.title("Spatial disparities")
    st.caption(
        "Combine density, distance to the core, and modal mix to spot fragile areas with limited rail-based access."
    )
    st.write(
        "From the overview’s broad strokes, we dive into the map to see how those patterns feel on the ground: dense, "
        "multi-mode Paris versus the looser weave of the outer ring. Each layer sharpens the picture of who is well served "
        "and who is left stretching for a train."
    )

    modes = sorted(stations["mode_primary"].unique())
    with st.expander("Filters", expanded=True):
        cols = st.columns(3)
        selected_modes = []
        for i, mode in enumerate(modes):
            if cols[i % 3].checkbox(mode, value=True):
                selected_modes.append(mode)
    max_distance = 40.0

    filtered = stations[
        stations["mode_primary"].isin(selected_modes)
        & (stations["distance_center_km"] <= max_distance)
    ]
    if filtered.empty:
        st.warning("No stations for this filter. Broaden the filter to see the map.")
        return
    filtered = _with_colors(filtered)

    view_state = pdk.ViewState(
        latitude=48.8566,
        longitude=2.3522,
        zoom=9,
        pitch=30,
    )
    layers = [
        idf_outline_layer(),
        hexagon_layer(filtered),
        station_scatter_layer(filtered),
    ]
    tooltip = {
        "html": (
            "<b>{nom_long}</b><br/>Modes: {mode_}"
            "<br/>Train: {train} | RER: {rer} | Metro: {metro} | Tram: {tramway} | VAL: {val}"
            "<br/>Distance to center: {distance_center_km} km"
        ),
        "style": {"color": "white"},
    }
    deck = pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=view_state,
        layers=list(layers),
        tooltip=tooltip,
    )
    st.pydeck_chart(deck, use_container_width=True)
    legend_cols = st.columns(5)
    for col, (mode, color) in zip(legend_cols, MODE_COLORS.items()):
        col.markdown(
            f"<div style='display:flex;align-items:center;'>"
            f"<div style='width:14px;height:14px;background:rgb({color[0]},{color[1]},{color[2]});margin-right:6px;'></div>"
            f"{mode}</div>",
            unsafe_allow_html=True,
        )
    st.write(
        "Hexagons aggregate nearby stations and lift areas with higher concentration into 3D columns; taller columns "
        "mean more stations packed together. Colored points still show individual stations and their modes."
    )
    st.write(
        f"Spatial disparities map: with {len(filtered)} stations on display, the hexagon ridge over central Paris shows "
        "tight spacing and multimodal overlap. As you move outward, the hexagons flatten and the colored points spread, "
        "revealing how rail access thins beyond the core—mirroring the modal split and ring gradients seen in the overview."
    )

    st.subheader("Which modes dominate each ring?")
    ring_mode = ring_distribution(filtered)
    mode_order = (
        ring_mode.groupby("mode_primary")["count"]
        .sum()
        .sort_values(ascending=False)
        .index.tolist()
    )
    fig = px.bar(
        ring_mode,
        x="ring",
        y="count",
        color="mode_primary",
        labels={"ring": "Ring", "count": "Stations", "mode_primary": "Mode"},
        barmode="stack",
        color_discrete_sequence=px.colors.qualitative.Set3,
        category_orders={"mode_primary": mode_order},
    )
    st.plotly_chart(fig, use_container_width=True)
    if not ring_mode.empty:
        top_ring = ring_mode.sort_values("count", ascending=False).iloc[0]
        st.write(
            f"Which modes dominate each ring? The stacked bars confirm the pattern: metro saturates the core, the 5–15 km band "
            f"mixes metro, tram, and RER, and beyond 15 km the balance tilts to train/RER. It echoes the overview: inner zones "
            "run on high-frequency metro/tram, while outer zones hinge on longer-haul rail."
        )

    st.subheader("Stations and their distance to the center")
    median_dist = filtered["distance_center_km"].median()
    far_share = (filtered["distance_center_km"] > 20).mean()
    st.write(
        f"Stations and distance to center: median distance is {median_dist:.1f} km, yet {far_share:.0%} of stations lie "
        "beyond 20 km. Those outer-ring communities bear the widest access gap—distance plus limited multimodality—just as "
        "we saw in the ring gradient and population contrasts."
    )

    st.subheader("How far each mode reaches")
    fig_box = px.box(
        filtered,
        x="mode_primary",
        y="distance_center_km",
        color="mode_primary",
        labels={"mode_primary": "Mode", "distance_center_km": "Distance to center (km)"},
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    st.plotly_chart(fig_box, use_container_width=True)
    st.write(
        "Distance by mode: metro hugs the center, tram radiates modestly, and RER/train stretch to 30–40 km. VAL spans niche "
        "corridors. This division of labor matches the earlier mode split: inner-city circulation by metro/tram, regional reach "
        "by RER/train—making outer areas vulnerable when heavy rail is the only option."
    )

    st.subheader("Stations per million residents (approx. by department)")
    ratio_df = stations_per_million_by_dept(filtered, population)
    if ratio_df.empty:
        st.warning("Not enough data to compute stations-per-million by department.")
    else:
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
        ratio_df["department"] = ratio_df["dept_guess"].map(dep_labels).fillna(ratio_df["dept_guess"])
        fig_ratio = px.bar(
            ratio_df.sort_values("stations_per_million", ascending=False),
            x="stations_per_million",
            y="department",
            orientation="h",
            labels={"stations_per_million": "Stations per million residents", "department": "Department"},
            color="stations_per_million",
            color_continuous_scale="Blues",
        )
        fig_ratio.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_ratio, use_container_width=True)
        st.write(
            "Stations per million residents: Paris sits far above others (dense grid, compact geography), with 92/95 following. "
            "Outer, larger departments like 77, 78, and 94 trail with thin ratios, meaning residents travel farther to reach rail "
            "and lean more on buses or cars. High ratios signal dense, multi-option service; low ratios flag structural access gaps "
            "in spread-out territories."
        )

    st.subheader("Frontier stations")
    farthest = (
        filtered[["nom_long", "mode_primary", "distance_center_km"]]
        .sort_values("distance_center_km", ascending=False)
        .head(10)
    )
    st.dataframe(farthest.reset_index(drop=True))
    st.write(
        "Farthest stations: these frontier stops, mostly train or a few RER, sit ~39–40 km out. They mark where rail-based "
        "accessibility ends and car/bus dependence grows, reinforcing the outer-ring disparities highlighted across the dashboard."
    )
