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
    circulo.update_traces(
        textinfo="label+value",
        sort=False,
        marker=dict(line=dict(color="black", width=2)),
    )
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

    # Métricas por minuto
    st.header("Métricas por minuto, top 15")
    jugadores["rank_valor"] = (
        jugadores["valor_mercado"].rank(ascending=False, method="min").astype(int)
    )
    metricas = jugadores.copy()
    mins = metricas["minutos_jugados"]
    metricas["goles_min"] = metricas["goles"] / mins
    metricas["goles_asist_min"] = (metricas["goles"] + metricas["asistencias"]) / mins
    metricas["asist_min"] = metricas["asistencias"] / mins
    metricas["goles_concedidos_min"] = metricas["goles_concedidos"] / mins
    metricas["amarillas_min"] = metricas["tarjetas_amarillas"] / mins
    metricas["rojas_min"] = metricas["tarjetas_rojas"] / mins

    def normalizar(s):
        return (s - s.min()) / (s.max() - s.min())

    metricas["agregada"] = (
        0.30 * normalizar(metricas["goles_min"])
        + 0.20 * normalizar(metricas["goles_asist_min"])
        + 0.15 * normalizar(metricas["asist_min"])
        - 0.15 * normalizar(metricas["goles_concedidos_min"])
        - 0.15 * normalizar(metricas["amarillas_min"])
        - 0.20 * normalizar(metricas["rojas_min"])
    )
    metrica = st.selectbox(
        "Métrica",
        [
            "agregada",
            "goles_min",
            "goles_asist_min",
            "asist_min",
            "goles_concedidos_min",
            "amarillas_min",
            "rojas_min",
        ],
    )
    if metrica in ["goles_concedidos_min", "amarillas_min", "rojas_min"]:
        if metrica == "goles_concedidos_min":
            metricas = metricas[metricas["posicion"] == "Portero"]
        top = metricas.sort_values(
            [metrica, "minutos_jugados"], ascending=[True, False]
        ).head(15)
    else:
        top = metricas.sort_values(metrica, ascending=False).head(15)
    top = top.iloc[::-1]
    top["texto"] = top["rank_valor"].astype(str) + "º en valor"
    fig = px.bar(
        top,
        x=metrica,
        y="nombre_jugador",
        orientation="h",
        text="texto",
        color="valor_mercado",
        hover_data=["seleccion_nacional", "minutos_jugados"],
        title=f"Top 15 · {metrica}",
    )
    fig.update_layout(height=600)
    st.plotly_chart(fig, width="stretch")
    top_valor = set(metricas.nlargest(15, "valor_mercado")["nombre_jugador"])
    st.write(
        f"Jugadores en común entre el Top 15 de rendimiento y el Top 15 de valor de mercado: "
        f"**{len(top_valor & set(top['nombre_jugador']))}**"
    )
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

with tabla_3:
    # Gráfico de cajas
    st.header("Número de tarjetas por partido")
    tarjetas = (
        eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])]
        .groupby("index_partido")
        .size()
    )
    partidos["tarjetas"] = partidos["index_partido"].map(tarjetas).fillna(0)
    cajas = px.box(
        data_frame=partidos,
        x="ronda",
        y="tarjetas",
        hover_name="nombre_partido",
        category_orders={"ronda": partidos["ronda"].unique()},
        labels={"tarjetas": "Targetas por partido"},
    )
    st.plotly_chart(cajas, width="stretch")

    # Gráfico intervención arbitral
    puntos = {"Yellow Card": 1, "Red Card": 3, "VAR Review": 1, "Goal": 0.2}
    eventos["puntos"] = eventos["tipo_evento"].map(puntos).fillna(0)
    partidos["indice_arbitral"] = (
        partidos["index_partido"]
        .map(eventos.groupby("index_partido")["puntos"].sum())
        .fillna(0)
    )
    st.header("Índice de intervención arbitral")
    st.caption("Valores de referencia: Amarilla = 1, Roja = 3, VAR = 1, Gol = 0.2")
    c1, c2 = st.columns(2)
    rondas_a8 = c1.multiselect(
        "Ronda", partidos["ronda"].unique(), default="Final", key="rondas_8"
    )
    equipos = c2.multiselect(
        "Selección",
        sorted(set(partidos["seleccion_local"]) | set(partidos["seleccion_visitante"])),
        key="equipos8",
    )
    p = partidos[partidos["ronda"].isin(rondas_a8)]
    if equipos:
        p = p[
            p["seleccion_local"].isin(equipos) | p["seleccion_visitante"].isin(equipos)
        ]
    media = (
        p.groupby("arbitro_partido")["indice_arbitral"]
        .mean()
        .sort_values()
        .reset_index()
    )

    fig = px.scatter(
        p,
        x="indice_arbitral",
        y="arbitro_partido",
        hover_name="nombre_partido",
        labels={
            "indice_arbitral": "Índice de intervención",
            "arbitro_partido": "Árbitro",
        },
    )

    fig.add_scatter(
        x=media["indice_arbitral"],
        y=media["arbitro_partido"],
        mode="markers",
        name="Media",
        marker=dict(symbol="circle", size=12, color="red"),
    )
    fig.update_layout(height=max(400, 25 * len(media)))
    st.plotly_chart(fig, width="stretch")
