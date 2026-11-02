import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import streamlit as st

eventos = pd.read_excel("eventosWC26.xlsx")
jugadores = pd.read_excel("jugadoresWC26.xlsx")
partidos = pd.read_excel("partidosWC26.xlsx")

partidos["nombre_partido"] = (
    partidos["index_partido"].astype(str)
    + " : "
    + partidos["seleccion_local"]
    + " "
    + partidos["marcador_local"].astype(str)
    + " - "
    + partidos["marcador_visitante"].astype(str)
    + " "
    + partidos["seleccion_visitante"]
)

eventos = eventos.merge(
    partidos[["index_partido", "ronda"]], how="left", on="index_partido"
)

st.title("Mundial 2026")
tabla_1, tabla_2, tabla_3 = st.tabs(["Partidos", "Jugadores", "Árbitros"])

with tabla_1:
    # Gráfico barras
    st.header("Eventos del partido")
    etiqueta = st.selectbox("Partido", partidos["nombre_partido"])
    partido_elegido = partidos[partidos["nombre_partido"] == etiqueta]
    id_partido = partido_elegido["index_partido"].iloc[0]
    eventos_partido = eventos[eventos["index_partido"] == id_partido].copy()
    eventos_partido["cantidad_eventos"] = 1
    barras = px.bar(
        data_frame=eventos_partido,
        x="minuto_evento",
        y="cantidad_eventos",
        hover_data=["nombre_jugador", "seleccion_evento"],
        color="tipo_evento",
        color_discrete_map={
            "Goal": "green",
            "Assist": "blue",
            "Yellow Card": "yellow",
            "Red Card": "red",
            "VAR Review": "purple",
            "Penalty Shootout Goal": "lightgreen",
            "Penalty Shootout Miss": "gray",
        },
        labels={
            "minuto_evento": "Minuto",
            "tipo_evento": "Evento",
            "cantidad_eventos": "Número de eventos",
        },
    )
    barras.update_traces(width=1)
    st.plotly_chart(barras, width="stretch")

    # Mapa de calor
    st.header("Mapa de calor")
    columna1, columna2 = st.columns(2)
    tipo_eleccion = columna1.multiselect(
        "Evento", eventos["tipo_evento"].unique(), default=["Goal"]
    )

    ronda = columna2.multiselect(
        "Rondas", eventos["ronda"].unique(), default=["Group Stage"]
    )

    ev = eventos[
        eventos["tipo_evento"].isin(tipo_eleccion)
        & eventos["ronda"].isin(ronda)
        & (eventos["minuto_evento"] < 121)
    ]
    fig = px.density_heatmap(
        ev,
        x="minuto_evento",
        y="tipo_evento",
        nbinsx=24,
        text_auto=".2f",
        color_continuous_scale="YlOrRd",
        labels={"minuto_evento": "Minuto (franjas de 5')", "tipo_evento": "Evento"},
    )
    st.plotly_chart(fig, width="stretch")

    goles = eventos[(eventos["tipo_evento"] == "Goal") & eventos["ronda"].isin(ronda)][
        "minuto_evento"
    ]
    franjas = (
        pd.cut(goles, bins=range(0, 125, 15), include_lowest=True)
        .value_counts()
        .sort_index()
    )
    st.write(
        f"**Franja de 15' con más goles:** {franjas.idxmax()} ({franjas.max()} goles)"
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Goles 1ª parte (≤45')", int((goles <= 45).sum()))
    m2.metric("Goles 2ª parte (46'-90')", int(((goles > 45) & (goles <= 90)).sum()))
    m3.metric("Goles prórroga (>90')", int((goles > 90).sum()))

    # Gráfico circular
    st.header("Eventos a favor y en contra de selecciones")
    seleccion = st.selectbox(
        "Selección",
        sorted(set(partidos["seleccion_local"]) | set(partidos["seleccion_visitante"])),
    )
    partidos_seleccion = partidos[
        (partidos["seleccion_local"] == seleccion)
        | (partidos["seleccion_visitante"] == seleccion)
    ]
    eventos_seleccion = eventos[
        eventos["index_partido"].isin(partidos_seleccion["index_partido"])
    ]
    positivo = eventos_seleccion["tipo_evento"].isin(
        ["Goal", "Assist", "Penalty Shootout Goal"]
    )

    propio = eventos_seleccion["seleccion_evento"] == seleccion
    eventos_seleccion["lado"] = "En contra"
    eventos_seleccion.loc[positivo == propio, "lado"] = "A favor"
    eventos_seleccion.loc[eventos_seleccion["tipo_evento"] == "VAR Review", "lado"] = (
        "Neutro"
    )
    eventos_seleccion["detalle"] = (
        eventos_seleccion["lado"] + ": " + eventos_seleccion["tipo_evento"]
    )
    eventos_seleccion = eventos_seleccion.sort_values("detalle")
    circulo = px.pie(
        data_frame=eventos_seleccion,
        names="detalle",
        color="lado",
        color_discrete_map={"A favor": "green", "En contra": "red", "Neutro": "gray"},
    )
    circulo.update_traces(textinfo="label+value")
    st.plotly_chart(circulo, width="stretch")


with tabla_2:
    # Gráfico de dispersión
    st.header("Valor mercado vs calificación media (más de 180 minutos)")
    c1, c2, c3 = st.columns(3)
    selec = c1.multiselect(
        "Selección",
        sorted(set(partidos["seleccion_local"]) | set(partidos["seleccion_visitante"])),
    )
    pos = c2.multiselect(
        "Posicion",
        jugadores["posicion"].unique(),
        default=jugadores["posicion"].unique(),
    )
    par_jug = c3.slider(
        "Partidos jugados",
        0,
        jugadores["partidos_jugados"].max(),
        (0, jugadores["partidos_jugados"].max()),
    )
    jug_val = jugadores[
        (jugadores["minutos_jugados"] >= 180)
        & jugadores["posicion"].isin(pos)
        & jugadores["partidos_jugados"].between(par_jug[0], par_jug[1])
    ]
    if selec:
        jug_val = jug_val[jug_val["seleccion_nacional"].isin(selec)]
    dispersion = px.scatter(
        jug_val,
        x="valor_mercado",
        y="calificacion_media",
        color="posicion",
        log_x=True,
        hover_name="nombre_jugador",
        hover_data=["seleccion_nacional", "partidos_jugados"],
        labels={
            "valor_mercado": "Valor de mercado (M€)",
            "calificacion_media": "Calificación media",
        },
    )
    st.plotly_chart(dispersion, width="stretch")
    st.write("")

    # Gráfico de burbujas
    st.header("Relación minutos jugados, calificación y valor mercado")
    c1, c2 = st.columns(2)
    sel = c1.multiselect(
        "Seleccion",
        sorted(set(partidos["seleccion_local"]) | set(partidos["seleccion_visitante"])),
        key="seleccion_6",
    )
    posicion = c2.multiselect(
        "Posicion",
        jugadores["posicion"].unique(),
        default=jugadores["posicion"].unique(),
        key="posiciones_6",
    )
    burbs = jugadores[
        (jugadores["minutos_jugados"] > 0) & jugadores["posicion"].isin(pos)
    ].copy()
    if sel:
        burbs = burbs[burbs["seleccion_nacional"].isin(sel)]
    burbs["goleador"] = "No ha marcado"
    burbs.loc[burbs["goles"] > 0, "goleador"] = "Ha marcado"
    fig = px.scatter(
        burbs,
        x="minutos_jugados",
        y="calificacion_media",
        size="valor_mercado",
        color="goleador",
        hover_name="nombre_jugador",
        hover_data=["seleccion_nacional", "posicion", "goles"],
        color_discrete_map={"Ha marcado": "red", "No ha marcado": "lightgray"},
        size_max=40,
        opacity=0.5,
    )
    st.plotly_chart(fig, width="stretch")
