import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import streamlit as st

eventos = pd.read_excel("Bloque_2/eventosWC26.xlsx")
jugadores = pd.read_excel("Bloque_2/jugadoresWC26.xlsx")
partidos = pd.read_excel("Bloque_2/partidosWC26.xlsx")

px.bar(data_frame=eventos, x="minuto_evento", y="tipo_evento")
plt.show()
