import streamlit as st


def render(stations, projects, population):
    st.title("Conclusions and next moves")
    st.write(
        "Across modes, rings, population, and station-per-capita ratios, the story is consistent: 995 stations span the region "
        "but access is core-heavy. Metro anchors the center; train/RER push reach outward; tram fills peri-urban gaps. The inner "
        "ring (5–15 km) holds the most stations, yet about a third of nodes sit beyond 20 km, where multimodality thins and car "
        "reliance grows. Department ratios underline it: Paris towers in stations-per-million, 92/95 follow, while large 77/78/91/94 "
        "carry many residents per station—frontline candidates for cold spots."
    )

    st.write(
        "Spatially, hexagons over Paris form a tall ridge of dense, multi-mode coverage; they flatten toward the edges, "
        "where colored points scatter and options narrow. The farthest stations—mostly train/RER ~39–40 km out—mark the "
        "frontier of rail access and the communities most exposed to long trips and single-mode dependence."
    )

    st.write(
        "On the project side, most initiatives sit in Planning/Financing/Works, so near-term openings are limited. New stations "
        "cluster in the outer ring and avoid overlaps with existing nodes, which helps extend reach but still leaves dark pockets. "
        "Tram and TZen/BRT dominate the expansion vision; metro/RER additions are few, implying suburban gains will come gradually "
        "via lighter modes and not a sudden wave of heavy rail."
    )

    st.write(
        "Quality-wise, the data is official and robust; missing fields are peripheral and do not weaken the findings. "
        "Projects are maintained by authorities (last full release 2021) and updated when new lines surface; no newer "
        "additions have appeared since."
    )

    st.subheader("Critiques")
    st.write(
        "Travel time exposes the friction: Cergy Préfecture → La Défense takes ~30 minutes, while Gare de Lyon → Villejuif "
        "is ~25 minutes despite being much closer. This mismatch shows why outer-ring links—not just more core capacity—are "
        "essential to balance access."
    )

    st.subheader("Actionable next steps")
    st.markdown(
        """
        1. Join stations to municipalities to compute stations-per-resident locally and flag cold spots.
        2. Add accessibility metrics (travel-time isochrones) to express proximity in minutes, not kilometers.
        3. Enrich project data with expected opening dates to simulate how coverage will improve over time.
        """
    )
