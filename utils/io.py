from pathlib import Path
import pandas as pd
import streamlit as st

from .prep import add_station_features, add_project_features, filter_idf_population


@st.cache_data(show_spinner=False)
def load_stations(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";")
    return add_station_features(df)


@st.cache_data(show_spinner=False)
def load_future_projects(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";")
    return add_project_features(df)


@st.cache_data(show_spinner=False)
def load_population(path: str) -> pd.DataFrame:
    df = pd.read_excel(Path(path))
    return filter_idf_population(df)
