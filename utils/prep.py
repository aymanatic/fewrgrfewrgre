import math
from typing import Dict, Tuple

import numpy as np
import pandas as pd


def _split_lat_lon(series: pd.Series) -> Tuple[pd.Series, pd.Series]:
    lat = series.str.split(",", expand=True)[0].astype(float)
    lon = series.str.split(",", expand=True)[1].astype(float)
    return lat, lon


def _mode_primary(mode_value: str) -> str:
    if not isinstance(mode_value, str):
        return "Other"
    return mode_value.split("/")[0].strip()


def _haversine(lat1, lon1, lat2, lon2):
    r = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    d_phi = np.radians(lat2 - lat1)
    d_lambda = np.radians(lon2 - lon1)
    a = np.sin(d_phi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(d_lambda / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def _distance_to_paris_center(lat: pd.Series, lon: pd.Series) -> pd.Series:
    return _haversine(lat, lon, 48.853, 2.3499)


def _ring(distance_km: float) -> str:
    if distance_km < 5:
        return "Paris core (<5 km)"
    if distance_km < 15:
        return "Inner ring (5-15 km)"
    return "Outer ring (>15 km)"


def _guess_department(lat: float, lon: float) -> str:
    # Rough bounding boxes for IDF departments (approximate, for ratio visual only)
    if 48.80 <= lat <= 48.90 and 2.23 <= lon <= 2.42:
        return "75"
    if 48.70 <= lat <= 48.95 and 2.15 <= lon <= 2.35:
        return "92"
    if 48.80 <= lat <= 48.98 and 2.38 <= lon <= 2.60:
        return "93"
    if 48.70 <= lat <= 48.83 and 2.37 <= lon <= 2.57:
        return "94"
    if 48.95 <= lat <= 49.20 and 1.60 <= lon <= 2.60:
        return "95"
    if 48.55 <= lat <= 49.00 and 1.45 <= lon <= 2.10:
        return "78"
    if 48.35 <= lat <= 48.75 and 1.90 <= lon <= 2.50:
        return "91"
    if 48.20 <= lat <= 49.00 and 2.50 <= lon <= 3.60:
        return "77"
    return None


def add_station_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["lat"], df["lon"] = _split_lat_lon(df["Geo Point"])
    df["mode_primary"] = df["mode_"].apply(_mode_primary)
    df["distance_center_km"] = _distance_to_paris_center(df["lat"], df["lon"])
    df["ring"] = df["distance_center_km"].apply(_ring)
    df["dept_guess"] = df.apply(lambda row: _guess_department(row["lat"], row["lon"]), axis=1)
    return df


def add_project_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["lat"], df["lon"] = _split_lat_lon(df["geo_point_2d"])
    df["PHASE"] = df["PHASE"].fillna("Unknown")
    df["STATUT"] = df["STATUT"].fillna("Unknown")
    df["MODE_"] = df["MODE_"].fillna("Unknown")
    return df


def filter_idf_population(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    idf_deps = {"75", "77", "78", "91", "92", "93", "94", "95"}
    df["dep_str"] = df["dep"].astype(str).str.zfill(2)
    return df[df["dep_str"].isin(idf_deps)]


def station_kpis(stations: pd.DataFrame, population: pd.DataFrame) -> Dict[str, float]:
    total_pop = population["p21_pop"].sum()
    kpis = {
        "total_stations": len(stations),
        "metro": int((stations["mode_primary"] == "METRO").sum()),
        "rer": int((stations["mode_primary"] == "RER").sum()),
        "tram": int((stations["mode_primary"] == "TRAM").sum()),
        "train": int((stations["mode_primary"] == "TRAIN").sum()),
        "val": int((stations["mode_primary"] == "VAL").sum()),
        "stations_per_million": float(
            round(len(stations) / (total_pop / 1_000_000), 1)
        )
        if total_pop > 0
        else math.nan,
        "median_distance_center": float(stations["distance_center_km"].median()),
    }
    return kpis


def mode_share(stations: pd.DataFrame) -> pd.DataFrame:
    return (
        stations.groupby("mode_primary")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def ring_distribution(stations: pd.DataFrame) -> pd.DataFrame:
    return (
        stations.groupby(["ring", "mode_primary"])
        .size()
        .reset_index(name="count")
    )


def ring_share(stations: pd.DataFrame) -> pd.DataFrame:
    return (
        stations.groupby("ring")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def population_top(population: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return population[["libgeo", "p21_pop"]].nlargest(n, "p21_pop")


def project_summary(projects: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    return {
        "by_phase": projects.groupby("PHASE").size().reset_index(name="count"),
        "by_status": projects.groupby("STATUT").size().reset_index(name="count"),
        "by_mode": projects.groupby("MODE_").size().reset_index(name="count"),
    }


def stations_per_million_by_dept(stations: pd.DataFrame, population: pd.DataFrame) -> pd.DataFrame:
    if "dept_guess" not in stations.columns:
        # Fallback: infer department on the fly
        stations = stations.copy()
        stations["dept_guess"] = stations.apply(
            lambda row: _guess_department(row.get("lat"), row.get("lon")), axis=1
        )
    dep_pop = population.groupby("dep_str")["p21_pop"].sum().reset_index()
    dep_stations = (
        stations.dropna(subset=["dept_guess"])
        .groupby("dept_guess")
        .size()
        .reset_index(name="stations")
    )
    merged = dep_stations.merge(dep_pop, left_on="dept_guess", right_on="dep_str", how="left")
    merged["stations_per_million"] = merged["stations"] / (merged["p21_pop"] / 1_000_000)
    return merged


def data_quality_report(df: pd.DataFrame, subset_cols=None) -> Dict[str, object]:
    subset_cols = subset_cols or df.columns.tolist()
    missing = df[subset_cols].isna().sum().sort_values(ascending=False)
    duplicate_rows = df.duplicated().sum()
    return {"missing": missing, "duplicates": int(duplicate_rows)}


def spot_check_counts(df: pd.DataFrame, spots: Dict[str, Tuple[float, float]], radius_km: float = 5.0):
    rows = []
    for name, (lat, lon) in spots.items():
        distances = _haversine(df["lat"], df["lon"], lat, lon)
        in_radius = df[distances <= radius_km]
        nearest_idx = distances.idxmin()
        nearest_name = df.loc[nearest_idx, "nom_long"] if len(df) else None
        rows.append(
            {
                "area": name,
                "stations_within_radius": int(len(in_radius)),
                "radius_km": radius_km,
                "nearest_station": nearest_name,
                "nearest_distance_km": float(distances.min()) if len(df) else float("nan"),
            }
        )
    return pd.DataFrame(rows)
