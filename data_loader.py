import sqlite3
import pandas as pd
import json
import os

def load_matches_data(cache_file='./data/matches_cache.json'):
    """Load all doubles matches data from CSV files with JSON caching"""

    if os.path.exists(cache_file):
        print("Loading matches from cache...")
        with open(cache_file, 'r') as f:
            matches_data = json.load(f)
        return pd.DataFrame(matches_data)
    
    print("Loading matches from CSV files...")
    all_matches = []
    for year in range(2000, 2025):
        csv_path = f'./data/tennis_atp/atp_matches_doubles_{year}.csv'
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path, index_col=False)
            all_matches.append(df)
            print(f"  Loaded {year}: {len(df)} matches")
    df_all_matches = pd.concat(all_matches, ignore_index=True)

    print("Saving to cache...")
    df_all_matches.to_json(cache_file, orient='records', indent=2)

    return df_all_matches

def load_players_data(cache_file='./data/players_cache.json'):
    """Load players data from SQLite database with JSON caching"""

    if os.path.exists(cache_file):
        print("Loading players from cache...")
        with open(cache_file, 'r') as f:
            players_data = json.load(f)
        return pd.DataFrame(players_data)

    print("Loading players from database...")
    conn = sqlite3.connect('./data/database.sqlite')
    df_players = pd.read_sql_query("SELECT * FROM players", conn)
    conn.close()

    print("Saving to cache...")
    df_players.to_json(cache_file, orient='records', indent=2)

    return df_players

if __name__ == "__main__":
    matches = load_matches_data()
    print(f"Loaded {len(matches)} matches")
    print(matches.head())

    players = load_players_data()
    print(f"Loaded {len(players)} players")
    print(players.head())