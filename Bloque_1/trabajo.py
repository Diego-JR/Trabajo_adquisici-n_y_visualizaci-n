import pandas as pd
import re
from sklearn.linear_model import LinearRegression

eurocopa_2001 = pd.read_csv("2001eurocopa_fem_stats.csv", sep=",")
match_lineups_2026 = pd.read_csv("2026match_lineups.csv", sep=";")
match_register_2026 = pd.read_csv("2026match_register.csv", sep=";")
nationalteams_2026 = pd.read_csv("2026nationalteams.csv", sep=",")
player_stats_2026 = pd.read_csv("2026player_stats.csv", sep=";")
squads_and_players_2026 = pd.read_csv("2026squads_and_players.csv", sep=";")
index_referees = pd.read_csv("index_referees.csv", sep=";")
matches_mundial202 = pd.read_csv("matches_mundial202.csv", sep=",")
partidos_2026 = pd.read_csv("matches_mundial2026.csv", sep=";")
tournament_stages = pd.read_csv("tournament_stages.csv", sep=",")
worldcup_venues = pd.read_csv("worldcup_venues.csv", sep=";")

lista_dfs = [
    (eurocopa_2001, "eurocopa_2001"),
    (match_lineups_2026, "match_lineups_2026"),
    (match_register_2026, "match_register_2026"),
    (nationalteams_2026, "nationalteams_2026"),
    (player_stats_2026, "player_stats_2026"),
    (squads_and_players_2026, "squads_and_players_2026"),
    (index_referees, "index_referees"),
    (matches_mundial202, "matches_mundial202"),
    (partidos_2026, "partidos_2026"),
    (tournament_stages, "tournament_stages"),
    (worldcup_venues, "worldcup_venues"),
]

# Visualización inicial
for df in lista_dfs:
    print(f"Información {df[1]}:")
    print(df[0].head(3))
    print(df[0].dtypes)
    print(df[0].info())
    print(df[0].columns)
    print("=" * 216)


partidos_2026 = partidos_2026.merge(
    tournament_stages[["stage_id", "stage_name"]], how="left", on="stage_id"
)

partidos_2026 = partidos_2026.merge(
    worldcup_venues[["venue_id", "stadium_name", "city", "country"]],
    how="left",
    on="venue_id",
)

partidos_2026 = partidos_2026.merge(
    nationalteams_2026[["team_id", "team_name"]],
    how="left",
    left_on="home_team_id",
    right_on="team_id",
)

partidos_2026 = partidos_2026.merge(
    nationalteams_2026[["team_id", "team_name"]],
    how="left",
    left_on="away_team_id",
    right_on="team_id",
    suffixes=("_home", "_away"),
)


partidos = partidos_2026.merge(
    index_referees[["referee_id", "name"]], how="left", on="referee_id"
)

partidos = partidos.set_index("match_id")
partidos = partidos.drop_duplicates()

columnas_nuevas = []

for columna in player_stats_2026.columns:
    if columna not in squads_and_players_2026.columns:
        columnas_nuevas.append(columna)
print(player_stats_2026.head())

jugadores = squads_and_players_2026.merge(
    player_stats_2026[["player_id"] + columnas_nuevas], how="left", on="player_id"
)

jugadores = jugadores.merge(
    nationalteams_2026[["team_id", "team_name"]], how="left", on="team_id"
)
jugadores = jugadores.drop_duplicates()

eventos = match_register_2026.merge(
    player_stats_2026[["player_id", "player_name"]],
    how="left",
    on="player_id",
)

eventos = eventos.merge(
    nationalteams_2026[["team_id", "team_name"]], how="left", on="team_id"
)

eventos = eventos.set_index("event_id")
eventos = eventos.drop_duplicates()


# Hacemos el drop de las columnas que no necesitamos
columnas_necesarias_partidos = [
    "date",
    "stage_name",
    "stadium_name",
    "result_type",
    "city",
    "country",
    "team_name_home",
    "team_name_away",
    "home_score",
    "away_score",
    "home_penalty_score",
    "away_penalty_score",
    "name",
]
for columna in partidos.columns:
    if columna not in columnas_necesarias_partidos:
        partidos = partidos.drop(columna, axis=1)


def hay_prorroga(row):
    if row == "Regular":
        return "No"
    else:
        return "Sí"


partidos["result_type"] = partidos["result_type"].apply(hay_prorroga)

columnas_necesarias_jugadores = [
    "player_name",
    "team_name",
    "club_team",
    "position",
    "market_value_eur",
    "matches_played",
    "minutes_played",
    "goals",
    "assists",
    "shots",
    "yellow_cards",
    "red_cards",
    "saves",
    "goals_conceded",
    "average_rating",
    "caps",
]
for columna in jugadores.columns:
    if columna not in columnas_necesarias_jugadores:
        jugadores = jugadores.drop(columna, axis=1)

columnas_necesarias_eventos = [
    "minute",
    "match_id",
    "player_name",
    "event_type",
    "team_name",
]

for columna in eventos.columns:
    if columna not in columnas_necesarias_eventos:
        eventos = eventos.drop(columna, axis=1)

partidos = partidos.rename(
    columns={
        "date": "fecha_partido",
        "stage_name": "ronda",
        "stadium_name": "estadio",
        "city": "ciudad_partido",
        "country": "pais_partido",
        "team_name_home": "seleccion_local",
        "team_name_away": "seleccion_visitante",
        "home_score": "marcador_local",
        "away_score": "marcador_visitante",
        "home_penalty_score": "penalty_local",
        "away_penalty_score": "penalty_visitante",
        "name": "arbitro_partido",
        "result_type": "prorroga",
    }
)

jugadores = jugadores.rename(
    columns={
        "team_name": "seleccion_nacional",
        "club_team": "club_jugador",
        "position": "posicion",
        "market_value_eur": "valor_mercado",
        "matches_played": "partidos_jugados",
        "minutes_played": "minutos_jugados",
        "goals": "goles",
        "assists": "asistencias",
        "shots": "tiros",
        "yellow_cards": "tarjetas_amarillas",
        "red_cards": "tarjetas_rojas",
        "saves": "paradas",
        "goals_conceded": "goles_concedidos",
        "average_rating": "calificacion_media",
        "caps": "partidos_seleccion",
    }
)

eventos = eventos.rename(
    columns={
        "minute": "minuto_evento",
        "match_id": "index_partido",
        "player_name": "nombre_jugador",
        "event_type": "tipo_evento",
        "team_name": "seleccion_evento",
    }
)

columnas_ordenadas_partidos = [
    "fecha_partido",
    "ronda",
    "estadio",
    "ciudad_partido",
    "pais_partido",
    "seleccion_local",
    "seleccion_visitante",
    "marcador_local",
    "marcador_visitante",
    "prorroga",
    "penalty_local",
    "penalty_visitante",
    "arbitro_partido",
]

partidos = partidos[columnas_ordenadas_partidos]

columnas_ordenadas_jugadores = [
    "player_name",
    "seleccion_nacional",
    "club_jugador",
    "partidos_seleccion",
    "posicion",
    "valor_mercado",
    "partidos_jugados",
    "minutos_jugados",
    "goles",
    "asistencias",
    "tiros",
    "tarjetas_amarillas",
    "tarjetas_rojas",
    "paradas",
    "goles_concedidos",
    "calificacion_media",
]
jugadores = jugadores[columnas_ordenadas_jugadores]

columnas_ordenadas_eventos = [
    "minuto_evento",
    "index_partido",
    "nombre_jugador",
    "tipo_evento",
    "seleccion_evento",
]
eventos = eventos[columnas_ordenadas_eventos]


pattern_1 = re.compile(r"(\d{2}) (June|July) (2026)")
pattern_2 = re.compile(r"(June|July) (\d{2}), (2026)")
pattern_3 = re.compile(r"(\d{2})-(jun|jul)-(\d{2,4})")
pattern_4 = re.compile(r"(2026)-(\d{2})-(\d{2})(?:T.*)?")
pattern_5 = re.compile(r"(\d{2})\.(\d{2})\.(2026)")
pattern_6 = re.compile(r"(Jun|Jul) (\d{2}) (2026)")
pattern_7 = re.compile(r"(2026)(\d{2})(\d{2})")
pattern_8 = re.compile(r"(\d{1,2}) de (junio|julio) de (2026)")
pattern_9 = re.compile(r"(\d{2})-(\d{2})-(2026)")


def convertir_mes_texto_en(mes):
    meses = {
        "June": "06",
        "Jun": "06",
        "July": "07",
        "Jul": "07",
        "junio": "06",
        "julio": "07",
        "jun": "06",
        "jul": "07",
    }
    return meses[mes]


def arreglar_pattern_1(match):
    dia, mes, ano = match.groups()
    return f"{dia}/{convertir_mes_texto_en(mes)}/{ano}"


def arreglar_pattern_2(match):
    mes, dia, ano = match.groups()
    return f"{dia}/{convertir_mes_texto_en(mes)}/{ano}"


def arreglar_pattern_3(match):
    dia, mes, ano = match.groups()
    if ano == "26":
        ano = "2026"
    return f"{dia}/{convertir_mes_texto_en(mes)}/{ano}"


def arreglar_pattern_4(match):
    ano, mes, dia = match.groups()
    return f"{dia}/{mes}/{ano}"


def arreglar_pattern_5(match):
    dia, mes, ano = match.groups()
    return f"{dia}/{mes}/{ano}"


def arreglar_pattern_6(match):
    mes, dia, ano = match.groups()
    return f"{dia}/{convertir_mes_texto_en(mes)}/{ano}"


def arreglar_pattern_7(match):
    ano, mes, dia = match.groups()
    return f"{dia}/{mes}/{ano}"


def arreglar_pattern_8(match):
    dia, mes, ano = match.groups()
    dia = dia.zfill(2)
    return f"{dia}/{convertir_mes_texto_en(mes)}/{ano}"


def arreglar_pattern_9(match):
    mes, dia, ano = match.groups()
    return f"{dia}/{mes}/{ano}"


def arreglar_fechas(row):
    if not row:
        return row

    if pattern_1.search(row):
        return pattern_1.sub(arreglar_pattern_1, row)
    elif pattern_2.search(row):
        return pattern_2.sub(arreglar_pattern_2, row)
    elif pattern_3.search(row):
        return pattern_3.sub(arreglar_pattern_3, row)
    elif pattern_4.search(row):
        return pattern_4.sub(arreglar_pattern_4, row)
    elif pattern_5.search(row):
        return pattern_5.sub(arreglar_pattern_5, row)
    elif pattern_6.search(row):
        return pattern_6.sub(arreglar_pattern_6, row)
    elif pattern_7.search(row):
        return pattern_7.sub(arreglar_pattern_7, row)
    elif pattern_8.search(row):
        return pattern_8.sub(arreglar_pattern_8, row)
    elif pattern_9.search(row):
        return pattern_9.sub(arreglar_pattern_9, row)

    return row


partidos["fecha_partido"] = partidos["fecha_partido"].apply(arreglar_fechas)

partidos["fecha_partido"] = pd.to_datetime(
    partidos["fecha_partido"], format="%d/%m/%Y", errors="coerce"
)

df_valor_mercado_seleccion = (
    jugadores.groupby("seleccion_nacional")["valor_mercado"].mean().copy()
)
df_valor_mercado_seleccion = df_valor_mercado_seleccion.reset_index()
df_valor_mercado_seleccion = df_valor_mercado_seleccion.rename(
    columns={"valor_mercado": "valor_mercado_medio_seleccion"}
)
jugadores = jugadores.merge(
    df_valor_mercado_seleccion, on="seleccion_nacional", how="left"
)
jugadores.loc[jugadores["valor_mercado"].isna(), "valor_mercado"] = jugadores.loc[
    jugadores["valor_mercado"].isna(), "valor_mercado_medio_seleccion"
]
jugadores = jugadores.drop("valor_mercado_medio_seleccion", axis=1)
jugadores = jugadores.rename(columns={"player_name": "nombre_jugador"})
jugadores = jugadores.set_index("nombre_jugador")


def imputar_calificacion(df, mask_grupo, feature):
    tiene_y = df["calificacion_media"].notna()

    entrenar = mask_grupo & tiene_y & df[feature].notna().all(axis=1)
    imputar = mask_grupo & ~tiene_y

    modelo = LinearRegression()
    modelo.fit(df.loc[entrenar, feature], df.loc[entrenar, "calificacion_media"])

    df.loc[imputar, "calificacion_media"] = modelo.predict(
        df.loc[imputar, feature].fillna(0)
    )


es_portero = jugadores["posicion"] == "GK"

imputar_calificacion(
    jugadores,
    ~es_portero,
    ["minutos_jugados", "goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"],
)
imputar_calificacion(
    jugadores,
    es_portero,
    ["paradas", "minutos_jugados", "goles_concedidos", "tarjetas_rojas"],
)
# Para jugadores no se usan paradas ni goles concedidos, ya que noo tiene sentido
# De la misma manera, para los porteros no se usan goles ni asistencias ni tarjetas amarilla, ya que una amarilla en un portero apenas influye.

jugadores["valor_mercado"] = jugadores["valor_mercado"].round(2)
jugadores["calificacion_media"] = jugadores["calificacion_media"].round(2)

partidos["fecha_partido"] = partidos["fecha_partido"].dt.date

## APARTADO 4
partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_local"] = partidos["penalty_local"] / 10

partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"] / 10


cambios = [
    "partidos_jugados",
    "minutos_jugados",
    "goles",
    "asistencias",
    "tiros",
    "tarjetas_amarillas",
    "tarjetas_rojas",
]

for cambio in cambios:
    jugadores[cambio] = jugadores[cambio].fillna(0)

mask_eventos = (eventos["minuto_evento"] >= 0) & (eventos["minuto_evento"] < 121)
eventos = eventos[mask_eventos]

partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx")
jugadores.to_excel("jugadoresWC2026.xlsx")
