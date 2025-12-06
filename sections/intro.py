import streamlit as st


def render():
    st.title("Transport Access Disparities in Île-de-France")
    st.subheader("Problem statement")
    st.write(
        "How evenly does the Île-de-France rail network (metro, RER, tram, train, VAL) provide access across "
        "the region? Where are the main hubs versus the blind spots, especially beyond the Paris core?"
    )

    st.write(
        "We follow a simple arc: start with the big picture (modes, rings, population), dive into spatial disparities "
        "to see who is left stretching for a train, then check whether future projects actually reach the gaps. Along "
        "the way, we keep data quality in view to trust what we see."
    )

    st.subheader("Datasets")
    st.write(
        "We combine three open datasets: station locations and modes (`data/stations.csv`), "
        "future projects with phases (`data/future_projects.csv`), and municipal population 2021 "
        "(`data/population.xlsx`). Together they show current coverage, planned expansions, and where people live."
    )

    st.subheader("Guiding questions")
    st.write(
        "How does density and modal mix change from Paris to the outer ring? Which territories look fragile "
        "because they have few stations or sit far from the core? Do planned projects target the least-served "
        "areas or reinforce already strong corridors?"
    )

    st.info("Use the left menu to explore KPIs, maps, project focus, and data quality checks.")
