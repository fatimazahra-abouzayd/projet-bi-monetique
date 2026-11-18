"""
Charge les fichiers CSV de data/raw/ dans le schéma `raw` de PostgreSQL.

Principe (c'est le "L" de ETL / ELT = Load) :
  1. on vide la table (TRUNCATE) pour pouvoir relancer le script sans doublons ;
  2. on copie le CSV avec la commande COPY de PostgreSQL (très rapide) ;
  3. on vérifie que le nombre de lignes en base = nombre de lignes du fichier.

Usage :
    python scripts/load_raw.py
"""

import csv
import os
import sys
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_CSV = RACINE / "data" / "raw"

# Ordre de chargement : référentiels d'abord, transactions ensuite
TABLES = [
    "banques", "mcc", "codes_reponse", "clients", "cartes",
    "commercants", "terminaux", "transactions", "declarations_fraude",
]


def connexion():
    load_dotenv(RACINE / ".env")
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        user=os.getenv("POSTGRES_USER", "bi"),
        password=os.getenv("POSTGRES_PASSWORD", "bi_password"),
        dbname=os.getenv("POSTGRES_DB", "monetique"),
    )


def charger_table(cur, table):
    fichier = DOSSIER_CSV / f"{table}.csv"
    with open(fichier, encoding="utf-8", newline="") as f:
        colonnes = next(csv.reader(f))  # 1re ligne = noms des colonnes
        nb_lignes_fichier = sum(1 for _ in f)

    cur.execute(f"TRUNCATE raw.{table}")
    sql = f"COPY raw.{table} ({', '.join(colonnes)}) FROM STDIN WITH (FORMAT csv, HEADER true)"
    with open(fichier, "rb") as f, cur.copy(sql) as copie:
        while bloc := f.read(1024 * 1024):
            copie.write(bloc)

    cur.execute(f"SELECT count(*) FROM raw.{table}")
    nb_lignes_base = cur.fetchone()[0]
    if nb_lignes_base != nb_lignes_fichier:
        raise RuntimeError(f"{table} : {nb_lignes_fichier} lignes dans le fichier, {nb_lignes_base} en base")
    return nb_lignes_base


def main():
    manquants = [t for t in TABLES if not (DOSSIER_CSV / f"{t}.csv").exists()]
    if manquants:
        sys.exit(f"Fichiers manquants : {manquants}. Lancez d'abord : python generator/generate_data.py")

    debut = time.time()
    with connexion() as conn, conn.cursor() as cur:
        for table in TABLES:
            n = charger_table(cur, table)
            print(f"  raw.{table:<22}{n:>10,} lignes ✔".replace(",", " "))
        # tout est validé d'un coup à la sortie du "with" (transaction) :
        # si une table échoue, rien n'est enregistré -> pas de base à moitié chargée
    print(f"\nChargement terminé en {time.time() - debut:.1f} s")


if __name__ == "__main__":
    main()
