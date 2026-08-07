import streamlit as st
import folium
from folium.plugins import Draw
from streamlit_folium import st_folium
import rasterio

from rasterio.windows import from_bounds

import numpy as np

def population_rectangle(

    tif_path,

    west,

    south,

    east,

    north

):

    with rasterio.open(tif_path) as src:

        window = from_bounds(

            west,

            south,

            east,

            north,

            src.transform

        )

        data = src.read(

            1,

            window=window

        )

    # remplacer les valeurs NoData

    data[data == -99999] = 0

    return int(np.sum(data))


# Configuration page
st.set_page_config(
    page_title="Carte du monde",
    layout="wide"
)

st.title("🌍 PopInSquare")


# Gestion de la réinitialisation de la carte
if "map_key" not in st.session_state:
    st.session_state.map_key = 0


# Création carte
m = folium.Map(
    location=[20, 0],
    zoom_start=3,


    zoom_control=False,
    scrollWheelZoom=True,
    dragging=True,
    doubleClickZoom=False,
    touchZoom=False,
    tiles=None,

    min_zoom=10,

    max_zoom=100
)

m.options['minZoom'] = 2

m.options['maxZoom'] = 15

folium.TileLayer(

    tiles="OpenStreetMap",

    no_wrap=True,

    control=False

).add_to(m)


# Outil de dessin rectangle
Draw(
    draw_options={
        "polyline": False,
        "polygon": False,
        "circle": False,
        "marker": False,
        "circlemarker": False,
        "rectangle": True
    },
    edit_options={
        "edit": True,
        "remove": True
    }
).add_to(m)


# Afficher carte
result = st_folium(
    m,
    width=1600,
    height=800,
    key=f"map_{st.session_state.map_key}"
)


# Affichage coordonnées
if result and result.get("last_active_drawing"):

    geometry = result["last_active_drawing"]["geometry"]

    coords = geometry["coordinates"][0]

    lons = [point[0] for point in coords]
    lats = [point[1] for point in coords]

    west = min(lons)
    east = max(lons)
    south = min(lats)
    north = max(lats)

    population = population_rectangle(

    "worldpop.tif",

    west,

    south,

    east,

    north

    )

    st.header(

    f"👥 Population estimée : {population:,} habitants"

    )


    st.subheader("📍 Zone sélectionnée")


    col1, col2 = st.columns(2)


    with col1:
        st.metric(
            "Latitude",
            f"{south:.4f}° → {north:.4f}°"
        )


    with col2:
        st.metric(
            "Longitude",
            f"{west:.4f}° → {east:.4f}°"
        )