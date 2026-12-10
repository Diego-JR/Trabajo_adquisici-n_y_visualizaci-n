"""Dashboard interactivo de estadios del Mundial 2026.
Ejecutar: streamlit run a.py
"""

import re
import unicodedata
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Estadios Mundial 2026", layout="wide")

RONDAS = {
    "GROUP_STAGE": "Fase de grupos",
    "Group Stage": "Fase de grupos",
    "LAST_32": "16avos",
    "Round of 32": "16avos",
    "LAST_16": "Octavos",
    "Round of 16": "Octavos",
    "QUARTER_FINALS": "Cuartos",
    "Quarter-finals": "Cuartos",
    "SEMI_FINALS": "Semifinales",
    "Semi-finals": "Semifinales",
    "THIRD_PLACE": "Tercer puesto",
    "Third-place match": "Tercer puesto",
    "FINAL": "Final",
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()

    return re.sub(r"[^a-z0-9]+", " ", s).strip()


@st.cache_data
def cargar():

    # Cargar estadios
    est = pd.read_excel("estadios_2026_geo.xlsx").dropna(subset=["lat", "lon"]).copy()

    # Cargar partidos
    m = pd.read_excel("partidosWC26.xlsx")

    # Comprobar columnas necesarias
    columnas = [
        "ronda",
        "estadio",
        "ciudad_partido",
        "marcador_local",
        "marcador_visitante",
    ]

    faltan = [c for c in columnas if c not in m.columns]

    if faltan:
        raise ValueError(f"Faltan columnas en partidosWC26.xlsx: {faltan}")

    # Crear diccionario de nombres, alias y ciudades
    claves = {}

    for _, e in est.iterrows():

        for k in [
            e["nombre"],
            *str(e.get("alias", "")).split(";"),
            str(e["ciudad"]).split(",")[0],
        ]:

            claves[norm(k)] = e["nombre"]

    # Buscar estadio
    def buscar(txt):

        if pd.isna(txt):
            return None

        v = norm(txt)

        if not v or v == "nan":
            return None

        return claves.get(v) or next(
            (n for k, n in claves.items() if k and (k in v or v in k)), None
        )

    # Asociar partidos con estadios
    m["estadio_n"] = [
        buscar(e) or buscar(c) for e, c in zip(m["estadio"], m["ciudad_partido"])
    ]

    # Calcular goles
    m["goles"] = m["marcador_local"].fillna(0) + m["marcador_visitante"].fillna(0)

    # Traducir rondas
    m["ronda"] = m["ronda"].astype(str).str.strip()

    m["ronda_es"] = m["ronda"].map(RONDAS).fillna(m["ronda"])

    return est, m


# Cargar datos
est, m = cargar()


# Título
st.title("Estadios del Mundial 2026")


# Selector de rondas
rondas = list(dict.fromkeys(r for r in RONDAS.values() if r in set(m["ronda_es"])))

sel = st.selectbox("Ronda", ["Todas"] + rondas)


# Filtrar partidos
f = m if sel == "Todas" else m[m["ronda_es"] == sel]


# Agrupar estadísticas por estadio
g = (
    f.groupby("estadio_n")
    .agg(partidos=("goles", "size"), goles=("goles", "sum"))
    .reset_index()
)


# Unir estadísticas con estadios
d = est.merge(g, left_on="nombre", right_on="estadio_n", how="left").fillna(
    {"partidos": 0, "goles": 0}
)


# Goles por partido
d["goles_por_partido"] = (d["goles"] / d["partidos"].where(d["partidos"] > 0)).round(2)


# Métricas
c1, c2, c3 = st.columns(3)

c1.metric("Partidos", int(d["partidos"].sum()))

c2.metric("Goles", int(d["goles"].sum()))

c3.metric(
    "Goles por partido",
    round(d["goles"].sum() / d["partidos"].sum(), 2) if d["partidos"].sum() else 0,
)


# Avisar de estadios no reconocidos
if m["estadio_n"].isna().any():

    st.warning(
        f"{int(m['estadio_n'].isna().sum())} partidos "
        "sin estadio reconocido: añade alias en la "
        "columna 'alias' del Excel."
    )


# Mapa interactivo detallado
jug = d[d["partidos"] > 0]

if jug.empty:

    st.info("No hay partidos registrados en esta ronda.")

else:

    fig = px.scatter_map(
        jug,
        lat="lat",
        lon="lon",
        size="partidos",
        color="goles",
        color_continuous_scale="YlOrRd",
        size_max=42,
        zoom=2.5,
        center={"lat": 38, "lon": -99},
        map_style="carto-voyager",
        hover_name="nombre",
        hover_data={
            "ciudad": True,
            "partidos": True,
            "goles": True,
            "goles_por_partido": True,
            "lat": False,
            "lon": False,
        },
        title=f"Estadios del Mundial 2026 · {sel}",
    )

    # Personalizar marcadores
    fig.update_traces(marker=dict(opacity=0.9))

    # Diseño del mapa
    fig.update_layout(
        height=720,
        margin=dict(l=0, r=0, t=55, b=0),
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", color="#263445", size=12),
        title=dict(font=dict(size=21, color="#263445")),
        coloraxis_colorbar=dict(title="Goles", thickness=15, len=0.75),
    )

    st.plotly_chart(fig, use_container_width=True)


# Tabla de estadísticas
st.dataframe(
    d[
        ["nombre", "ciudad", "pais", "partidos", "goles", "goles_por_partido"]
    ].sort_values("partidos", ascending=False),
    hide_index=True,
    use_container_width=True,
)
