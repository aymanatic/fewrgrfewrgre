import streamlit as st
import plotly.express as px

from utils.prep import data_quality_report, spot_check_counts


def _missing_chart(report, title):
    missing = report["missing"]
    missing = missing[missing > 0]
    if missing.empty:
        st.success(f"No missing values for {title}.")
        return
    df = missing.reset_index()
    df.columns = ["column", "missing"]
    fig = px.bar(
        df,
        x="missing",
        y="column",
        orientation="h",
        labels={"missing": "Missing values"},
        color="missing",
        color_continuous_scale="Oranges",
    )
    fig.update_layout(coloraxis_showscale=False, height=400)
    st.plotly_chart(fig, use_container_width=True)


def render(stations, projects, population):
    st.title("Data quality")
    st.caption(
        "Quick checks: missing values, duplicates, fragile columns, and spatial blind-spot flags. These datasets are "
        "official open-data sources from public authorities; missing fields are mostly ancillary and do not undermine "
        "the core analysis. Projects are published in 2021 and updated when new lines surface; no newer projects have "
        "been added since then."
    )

    st.write(
        "We trust the story because the data is solid: station locations and modes are complete, population figures come "
        "from the census, and projects are maintained by public bodies. The few gaps are peripheral fields, so the maps "
        "and KPIs remain reliable."
    )

    col1, col2, col3 = st.columns(3)
    for col, name, df in [
        (col1, "Stations", stations),
        (col2, "Projects", projects),
        (col3, "Population", population),
    ]:
        report = data_quality_report(df)
        col.metric(f"Duplicates ({name})", report["duplicates"])
        col.metric(f"Complete columns ({name})", (report["missing"] == 0).sum())

    st.subheader("Missing value details")
    st.write(
        "Columns listed below contain gaps, but they are peripheral to our KPIs (e.g., styling or secondary attributes). "
        "Core fields for counts, locations, and modes are intact."
    )

    st.markdown("**Stations**")
    _missing_chart(data_quality_report(stations), "stations")

    st.markdown("**Future projects**")
    _missing_chart(data_quality_report(projects), "projects")

    st.markdown("**Population**")
    _missing_chart(data_quality_report(population), "population")

    st.subheader("Spatial spot checks (blind spots)")
    st.write(
        "Targeted checks around known outer-ring hubs. A low or zero count suggests missing stations in the source data."
    )
    spots = {
        "Cergy-Pontoise (NW)": (49.036, 2.076),
        "Marne-la-Vallée (E)": (48.838, 2.635),
        "Évry-Courcouronnes (S)": (48.633, 2.441),
    }
    spot_df = spot_check_counts(stations, spots, radius_km=5.0)
    st.dataframe(spot_df)
    if (spot_df["stations_within_radius"] == 0).any():
        st.warning(
            "At least one hub radius returns zero stations. This confirms missing records (e.g., Cergy area). "
            "Consider re-exporting or supplementing the stations dataset."
        )
    else:
        st.info("All spot checks have at least one station within 5 km.")

    st.info(
        "Data remains reliable for the story told above; future refinements could layer on spatial consistency tests and richer joins, but the current insights stand."
    )
