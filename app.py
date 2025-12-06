import streamlit as st
from streamlit_option_menu import option_menu

from utils.io import load_future_projects, load_population, load_stations
from sections import intro, overview, deep_dives, future_projects, data_quality, conclusions


st.set_page_config(
    page_title="IDF Mobility Access",
    layout="wide",
    page_icon="assets/favicon.png",
)


@st.cache_data(show_spinner=False)
def load_all_data():
    stations = load_stations("data/stations.csv")
    projects = load_future_projects("data/future_projects.csv")
    population = load_population("data/population.xlsx")
    return stations, projects, population


def sidebar_menu():
    with st.sidebar:
        st.title("🚇 Access IDF")
        choice = option_menu(
            "",
            [
                "Intro",
                "Overview",
                "Spatial disparities",
                "Future projects",
                "Data quality",
                "Conclusions",
            ],
            icons=[
                "info-circle",
                "bar-chart-line",
                "geo-alt",
                "map",
                "shield-check",
                "check2-circle",
            ],
            menu_icon=None,
            default_index=0,
        )
        st.caption(
            "Disparities in access to transport in Île-de-France. "
            "Data: stations, future projects, municipal population."
        )
    return choice


def main():
    stations, projects, population = load_all_data()
    page = sidebar_menu()

    if page == "Intro":
        intro.render()
    elif page == "Overview":
        overview.render(stations, population)
    elif page == "Spatial disparities":
        deep_dives.render(stations, population)
    elif page == "Future projects":
        future_projects.render(projects, stations)
    elif page == "Data quality":
        data_quality.render(stations, projects, population)
    elif page == "Conclusions":
        conclusions.render(stations, projects, population)


if __name__ == "__main__":
    main()
