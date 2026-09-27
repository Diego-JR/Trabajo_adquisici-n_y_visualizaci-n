import pandas as pd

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

# PRORROGA
# partidos_2026 = partidos_2026.merge(
#     tournament_stages[["stage_id", "stage_name"]], how="left", on="stage_id"
# )

partidos = partidos_2026.merge(
    index_referees[["referee_id", "name"]], how="left", on="referee_id"
)

partidos = partidos.set_index("match_id")
partidos = partidos.drop_duplicates()
print(partidos.columns)
print(partidos.head())
