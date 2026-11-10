
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


class PostgresRepository:

    def __init__(self):
        projeto = Path(__file__).resolve().parents[2]
        load_dotenv(projeto / ".env", override=True)

    def connect(self):
        return psycopg.connect(
            host="127.0.0.1",
            port=5433,
            dbname="f1_db",
            user="f1_user",
            password=os.getenv("DB_PASSWORD")
        )

    def save_all(self, df):
        with self.connect() as conn:
            with conn.cursor() as cursor:
                self.save_drivers(cursor, df)
                self.save_constructors(cursor, df)
                self.save_races(cursor, df)
                self.save_results(cursor, df)

        print("Todos os dados foram salvos com sucesso!")

    def save_drivers(self, cursor, df):
        pilotos = df.drop_duplicates(
            subset=["driver_id"]
        )

        for piloto in pilotos.itertuples(index=False):
            cursor.execute("""
                INSERT INTO drivers (
                    driver_id,
                    driver_name
                )
                VALUES (%s, %s)
                ON CONFLICT (driver_id)
                DO UPDATE SET
                    driver_name = EXCLUDED.driver_name
            """, (
                piloto.driver_id,
                piloto.driver_name
            ))

    def save_constructors(self, cursor, df):
        equipes = df.drop_duplicates(
            subset=["constructor_id"]
        )

        for equipe in equipes.itertuples(index=False):
            cursor.execute("""
                INSERT INTO constructors (
                    constructor_id,
                    constructor_name
                )
                VALUES (%s, %s)
                ON CONFLICT (constructor_id)
                DO UPDATE SET
                    constructor_name = EXCLUDED.constructor_name
            """, (
                equipe.constructor_id,
                equipe.constructor_name
            ))

    def save_races(self, cursor, df):
        corridas = df.drop_duplicates(
            subset=["season", "round"]
        )

        for corrida in corridas.itertuples(index=False):
            cursor.execute("""
                INSERT INTO races (
                    season,
                    round
                )
                VALUES (%s, %s)
                ON CONFLICT (season, round)
                DO NOTHING
            """, (
                corrida.season,
                corrida.round
            ))

    def save_results(self, cursor, df):
        for resultado in df.itertuples(index=False):
            cursor.execute("""
                INSERT INTO results (
                    season,
                    round,
                    driver_id,
                    constructor_id,
                    grid,
                    position,
                    points
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (season, round, driver_id)
                DO UPDATE SET
                    constructor_id = EXCLUDED.constructor_id,
                    grid = EXCLUDED.grid,
                    position = EXCLUDED.position,
                    points = EXCLUDED.points
            """, (
                resultado.season,
                resultado.round,
                resultado.driver_id,
                resultado.constructor_id,
                resultado.grid,
                resultado.position,
                resultado.points
            ))
