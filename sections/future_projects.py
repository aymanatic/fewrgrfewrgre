import streamlit as st
import plotly.express as px
import pandas as pd
import pydeck as pdk

from utils.prep import project_summary, _haversine
from utils.viz import projects_scatter_layer, station_scatter_layer, MODE_COLORS, idf_outline_layer


def render(projects, stations):
    st.title("Future projects")
    st.caption(
        "Goal: spot where new rail capacity will land, whether it targets underserved outer-ring areas, "
        "and which modes will expand the most."
    )
    st.write(
        "After seeing today’s gaps, this page asks a simple question: do planned projects actually reach the people who "
        "need them most? Orange dots and phase/mode bars tell whether the outer ring will catch up or continue to lag."
    )

    projects = projects.dropna(subset=["lat", "lon"])
    if projects.empty:
        st.warning("No geolocated projects to display.")
        return

    mode_map = {
        1: "Metro",
        2: "Bus rapid / TZen",
        3: "Tram",
        4: "Train / RER",
    }
    phase_map = {
        1: "Studies",
        2: "Design",
        3: "Execution",
        4: "Service prep",
    }
    projects = projects.copy()
    projects["mode_label"] = projects["MODE_"].map(mode_map).fillna("Other")
    projects["phase_label"] = projects["PHASE"].map(phase_map).fillna("Other")

    summaries = project_summary(projects)
    col1, col2, col3 = st.columns(3)
    col1.metric("Projects listed", f"{len(projects)}")
    top_phase = (
        projects.groupby("phase_label").size().reset_index(name="count").sort_values("count", ascending=False).iloc[0]
    )
    col2.metric(
        "Dominant phase",
        f"{top_phase['phase_label']} ({top_phase['count']})",
        help="Project lifecycle stage with the most items (e.g., Studies, Execution).",
    )
    top_mode = (
        projects.groupby("mode_label").size().reset_index(name="count").sort_values("count", ascending=False).iloc[0]
    )
    col3.metric(
        "Most planned mode",
        f"{top_mode['mode_label']} ({top_mode['count']})",
        help="Transport mode with the highest project count (e.g., Metro, Tram, Train/RER).",
    )

    st.subheader("Project map")
    st.write(
        "Projects (orange) are overlaid on all existing stations. When a project sits on top of an existing station, "
        "only the station marker remains; orange dots signal genuinely new locations or modes. This makes it easy to see "
        "where capacity truly grows versus where it simply layers on top of today’s nodes."
    )

    # Keep project points only if they are not co-located with an existing station (within 200 m).
    proj = projects.copy()
    dist_matrix = _haversine(
        proj["lat"].values[:, None],
        proj["lon"].values[:, None],
        stations["lat"].values,
        stations["lon"].values,
    )
    proj["min_station_km"] = dist_matrix.min(axis=1)
    new_projects = proj[proj["min_station_km"] > 0.2]  # >200 m away

    view_state = pdk.ViewState(latitude=48.86, longitude=2.35, zoom=9, pitch=40)
    layers = [
        idf_outline_layer(),
        station_scatter_layer(stations),
        projects_scatter_layer(new_projects),
    ]
    tooltip = {
        "html": "<b>{NOM_PROJET}</b><br/>Mode: {mode_label}<br/>Phase: {phase_label}<br/>Status: {STATUT}",
        "style": {"color": "white"},
    }
    deck = pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=view_state,
        layers=list(layers),
        tooltip=tooltip,
    )
    st.pydeck_chart(deck, use_container_width=True)
    legend_cols = st.columns(2)
    legend_cols[0].markdown(
        "<div style='display:flex;align-items:center;'>"
        "<div style='width:14px;height:14px;background:rgba(255,140,0,0.7);margin-right:6px;'></div>"
        "Future projects</div>",
        unsafe_allow_html=True,
    )
    legend_cols[1].markdown(
        "<div style='display:flex;align-items:center;'>"
        "<div style='width:14px;height:14px;background:rgb(0,122,255);margin-right:6px;'></div>"
        "Existing stations</div>",
        unsafe_allow_html=True,
    )
    st.write(
        f"Overlaying {len(new_projects)} new station points (filtered to avoid overlaps with the {len(stations)} existing stations) "
        "shows a clear outer-ring push: most orange dots sit beyond the core, aiming to stretch reach where today’s map looked sparse. "
        "It’s a good sign for the blind spots we flagged earlier, but you can still see dark pockets with no orange nearby—evidence that "
        "some gaps will persist unless future waves target them explicitly."
    )

    st.subheader("Project breakdown")
    col_a, col_b = st.columns(2)
    phase_counts = (
        projects.groupby("phase_label").size().reset_index(name="count").sort_values("count", ascending=False)
    )
    fig_phase = px.bar(
        phase_counts,
        x="phase_label",
        y="count",
        labels={"phase_label": "Phase", "count": "Projects"},
        color="phase_label",
        color_discrete_sequence=px.colors.qualitative.Set1,
    )
    col_a.plotly_chart(fig_phase, use_container_width=True)

    mode_counts = (
        projects.groupby("mode_label").size().reset_index(name="count").sort_values("count", ascending=False)
    )
    fig_mode = px.bar(
        mode_counts,
        x="mode_label",
        y="count",
        labels={"mode_label": "Mode", "count": "Projects"},
        color="mode_label",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    col_b.plotly_chart(fig_mode, use_container_width=True)
    st.write(
        "Put together, the charts tell a slow-burn story. Most projects sit in studies/design, and status bars show Planning "
        "and Financing dwarf Testing/Commissioning—so quick wins are rare. Tram and TZen/BRT dominate the pipeline; metro and "
        "heavy rail barely move the needle. The outer ring will improve, but gradually and mainly through lighter modes."
    )

    st.subheader("Administrative status")
    status_map = {
        9: "Planning",
        3: "Public inquiry (consultation / regulatory review)",
        7: "Financing (funding approvals)",
        4: "Works (construction)",
        5: "Testing (operational / safety)",
        8: "Commissioning (opening)",
        1: "Studies",
        2: "Design",
        6: "Service prep",
    }
    status_counts = summaries["by_status"].copy()
    status_counts["status_label"] = status_counts["STATUT"].map(status_map).fillna("Other")
    status_counts["status_display"] = status_counts["STATUT"].astype(str) + " – " + status_counts["status_label"]
    status_order = [
        "Planning",
        "Public inquiry (consultation / regulatory review)",
        "Financing (funding approvals)",
        "Works (construction)",
        "Testing (operational / safety)",
        "Commissioning (opening)",
        "Studies",
        "Design",
        "Service prep",
        "Other",
    ]
    status_counts["status_label_cat"] = pd.Categorical(
        status_counts["status_label"], categories=status_order, ordered=True
    )
    status_counts = status_counts.sort_values("status_label_cat")
    fig_status = px.bar(
        status_counts,
        x="status_display",
        y="count",
        labels={"status_display": "Status", "count": "Projects"},
        color="status_display",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig_status.update_layout(showlegend=False)
    st.plotly_chart(fig_status, use_container_width=True)

    st.write(
        "The status view fits the same pattern: lots of Planning and Financing, very few items in Public inquiry, and "
        "only a sprinkle in Testing or Commissioning. In plain terms, most promises are still on paper or mid-construction. "
        "The outer-ring gaps we flagged earlier won’t close overnight; improvements will trickle in as these projects inch forward."
    )
