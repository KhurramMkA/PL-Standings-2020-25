import os
import json
import requests
import pandas as pd
from mysql import connector
from dotenv import load_dotenv


load_dotenv()


API_KEY = os.getenv("API_KEY")
#print(API_KEY)
API_HOST = os.getenv("API_HOST")
SEASON = 2024
LEAGUE_ID = 39


url = "https://api-football-v1.p.rapidapi.com/v3/fixtures/headtohead"
headers = {
	"x-rapidapi-key": API_KEY,
	"x-rapidapi-host": API_HOST
}
querystring = {"league": LEAGUE_ID,
               "season": SEASON}


print(querystring)


# ------------------------------------- EXTRACT ---------------------------------------------------


response = requests.get(url=url,
                        headers=headers,
                        params=querystring)


payload = response.json()
#payload


formatted_response = json.dumps(payload, indent=4)
#print(formatted_response)


# ------------------------------------- FORMAT ---------------------------------------------------

payload


#payload["response"]
#payload["response"][0]
#payload["response"][0]["league"]
#payload["response"][0]["league"]["standings"]
payload["response"][0]["league"]["standings"][0]

standings_list = payload["response"][0]["league"]["standings"][0]
standings_list


formatted_standings_list = json.dumps(standings_list, indent=4)
print(f"\n\n\n{formatted_standings_list}")


# ------------------------------------- TRANSFORM ---------------------------------------------------

liverpool_points = standings_list[0]['points']
print(liverpool_points)


rows = []
column_names = ['season', 'position', 'team_id', 'team', 'played', 'won', 'draw', 'lost', 'goals_for', 'goals_against', 'goal_diff', 'points', 'form']

for club in standings_list:
    season = 2024
    position = club['rank']
    team_id = club['team']['id']
    team = club['team']['name']
    played = club['all']['played']
    won = club['all']['win']
    draw = club['all']['draw']
    lost = club['all']['lose']
    goals_for = club['all']['goals']['for']
    goals_against = club['all']['goals']['against']
    goal_diff = club['goalsDiff']
    points = club['points']
    form = club['form']

    tuple_of_club_record = (season, position, team_id, team, played, won, draw, lost, goals_for, goals_against, goal_diff, points, form)

    rows.append(tuple_of_club_record)
	
print(rows)


df = pd.DataFrame(rows, columns=column_names)
df.head(20)
df.info()


# ------------------------------------- LOAD ---------------------------------------------------

MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_PORT = os.getenv("MYSQL_PORT")
MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE")


server_conn = connector.connect(
    host = MYSQL_HOST,
    port = MYSQL_PORT,
    user = MYSQL_USER,
    password = MYSQL_PASSWORD,
    connection_timeout=10,
    autocommit = False,
    raise_on_warnings = True
)

server_cur = server_conn.cursor()
print(f"[SUCCESS] - Connected to MySQL server!")

server_cur.close()
server_conn.close()


db_connection = connector.connect(
    host = MYSQL_HOST,
    port = MYSQL_PORT,
    user = MYSQL_USER,
    password = MYSQL_PASSWORD,
    database = MYSQL_DATABASE
)

cur = db_connection.cursor()
print(f"[SUCCESS] - Connection to database is successful!!!")


#sql_table = "standings_not_a_real_table"
sql_table = "standings"
cur.execute("SHOW TABLES LIKE %s", (f"{sql_table}",))

if cur.fetchone() is None:
    raise SystemExit(f"Table {sql_table} is NOT found...please create it...")
else:
    print(f"[SUCCESS] - This table {sql_table} exists! Continue to next phase ! ")


user_team = "'Liverpool'; DROP TABLE standings"
cur.execute("SELECT * FROM standings WHERE team = %s", (user_team,))


# Start the Upsert operation

table_cols = ['season', 'position', 'team_id', 'team', 'played', 'won', 'draw', 'lost', 'goals_for', 'goals_against', 'goal_diff', 'points', 'form']

standings_df = df[table_cols]

standings_records_tuples = standings_df.itertuples(index=False, name=None)

list_of_standings_records_tuples = list(standings_records_tuples)

UPSERT_SQL = f"""
INSERT INTO {sql_table}
(season, position, team_id, team, played, won, draw, lost, goals_for, goals_against, goal_diff, points, form)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) AS src
ON DUPLICATE KEY UPDATE
position         = src.position,
team             = src.team,
played           = src.played,
won              = src.won,
draw             = src.draw,
lost             = src.lost,
goals_for        = src.goals_for,
goals_against    = src.goals_against,
goal_diff        = src.goal_diff
points           = src.points,
form             = src.form
"""


no_of_rows_uploaded_to_mysql = len(list_of_standings_records_tuples)


try:
    cur.executemany(UPSERT_SQL, list_of_standings_records_tuples)
    db_connection.commit()
    print(f"[SUCCESS] - Upsert attempted for {no_of_rows_uploaded_to_mysql} ")
except Exception as e:
    db_connection.rollback()
    print(f"[ERROR] - Rolled back due to this....: {e}")
finally:
    cur.close()
    db_connection.close()
    print("All database connections now closed. \n\nClean up completed.")