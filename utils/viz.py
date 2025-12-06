import pydeck as pdk


MODE_COLORS = {
    "METRO": [0, 122, 255],
    "RER": [255, 99, 71],
    "TRAM": [46, 204, 113],
    "TRAIN": [155, 89, 182],
    "VAL": [255, 193, 7],
    "Autres": [128, 128, 128],
}


def station_scatter_layer(df):
    return pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position=["lon", "lat"],
        get_radius=120,
        radius_min_pixels=3,
        get_fill_color=[0, 122, 255],
        pickable=True,
    )


def projects_scatter_layer(df):
    return pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position=["lon", "lat"],
        get_radius=160,
        radius_min_pixels=4,
        get_fill_color=[255, 140, 0, 180],
        pickable=True,
    )


def hexagon_layer(df):
    return pdk.Layer(
        "HexagonLayer",
        data=df,
        get_position=["lon", "lat"],
        radius=400,
        elevation_scale=20,
        elevation_range=[0, 500],
        pickable=False,
        extruded=True,
    )


def heatmap_layer(df):
    return pdk.Layer(
        "HeatmapLayer",
        data=df,
        get_position=["lon", "lat"],
        aggregation="SUM",
        intensity=1,
        radius_pixels=80,
    )


def idf_outline_layer():
    # Approximate Île-de-France boundary (bounding box) for context only.
    coords = [
        [1.45, 48.15],
        [1.45, 49.25],
        [3.60, 49.25],
        [3.60, 48.15],
        [1.45, 48.15],
    ]
    feature = {
        "type": "Feature",
        "geometry": {"type": "LineString", "coordinates": coords},
        "properties": {"name": "Île-de-France (approx.)"},
    }
    return pdk.Layer(
        "GeoJsonLayer",
        data={"type": "FeatureCollection", "features": [feature]},
        stroked=True,
        filled=False,
        get_line_color=[200, 0, 0],
        get_line_width=2,
        pickable=False,
    )
