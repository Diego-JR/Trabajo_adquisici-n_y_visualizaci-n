import pandas as pd
import plotly.express as px
import streamlit as st

eventos = pd.read_csv("eventosWC26.xlsx")
jugadores = pd.read_csv("jugadoressWC26.xlsx")
partidos = pd.read_csv("partidosWC26.xlsx")
