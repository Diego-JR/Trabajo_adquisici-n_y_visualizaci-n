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

    
