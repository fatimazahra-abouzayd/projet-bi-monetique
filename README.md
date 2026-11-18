# Plateforme BI Monétique & Détection de Fraude

Projet de Business Intelligence de bout en bout sur des données monétiques (cartes bancaires, GAB, TPE, e-commerce) :
de la donnée brute jusqu'aux tableaux de bord Power BI, avec de l'IA pour la détection de fraude et un assistant en langage naturel.

> Toutes les données sont **synthétiques** (générées) et toutes les banques/enseignes sont **fictives**.

## Problématique métier
Une banque veut :
- suivre l'activité monétique (volumes, montants, panier moyen, saisonnalité) ;
- superviser son parc de GAB et TPE (disponibilité, taux de rejet, incidents) ;
- détecter la fraude carte (cartes clonées, tests de cartes, retraits en rafale...) ;
- interroger ses données en langage naturel.

## Architecture (cible)
```
Générateur Python ─► PostgreSQL ─► dbt (modèle en étoile) ─┬─► Power BI
                                                           ├─► ML fraude (XGBoost + SHAP)
                                                           └─► Assistant IA Text-to-SQL (Streamlit + LLM)
                     Orchestration Airflow | Docker | GitHub
```

## Avancement
- [x] Étape 1 — Générateur de données monétiques synthétiques
- [x] Étape 2 — Entrepôt de données PostgreSQL (couche raw) + Docker Compose
- [ ] Étape 3 — Transformations dbt & modèle en étoile
- [ ] Étape 4 — Tableaux de bord Power BI
- [ ] Étape 5 — Détection de fraude (Machine Learning)
- [ ] Étape 6 — Assistant IA Text-to-SQL
- [ ] Étape 7 — Orchestration & Docker

## Structure du projet
```
generator/            Générateur de données synthétiques (Python)
data/raw/             CSV générés (non versionnés)
warehouse/init/       Scripts SQL de création de la base (schéma raw)
scripts/              Chargement des CSV dans PostgreSQL
docker-compose.yml    Services Docker (PostgreSQL, puis API, web...)
dbt/                  (à venir) Transformations & modèle en étoile
powerbi/              (à venir) Tableaux de bord
ml/                   (à venir) Détection de fraude
api/  web/            (à venir) API FastAPI + application React
.github/workflows/    (à venir) CI GitHub Actions
```

## Démarrage rapide
Prérequis : Python 3.12+, Docker Desktop.
```bash
# 1. Environnement Python
python -m venv .venv
.venv\Scripts\activate              # Windows  (Linux/Mac : source .venv/bin/activate)
pip install -r requirements.txt

# 2. Générer les données
python generator/generate_data.py   # écrit les CSV dans data/raw/

# 3. Lancer PostgreSQL et charger les données brutes
copy .env.example .env              # Linux/Mac : cp .env.example .env
docker compose up -d
python scripts/load_raw.py
```

## Les données générées (`data/raw/`)
| Fichier | Contenu |
|---|---|
| `banques.csv` | 6 banques fictives |
| `clients.csv` | Clients porteurs de carte (ville, segment, banque) |
| `cartes.csv` | Cartes Visa/Mastercard, gamme, plafonds, dates, statut |
| `commercants.csv` | Commerçants avec code MCC, ville, banque acquéreur |
| `terminaux.csv` | GAB et TPE géolocalisés |
| `mcc.csv` | Catégories de commerçants (Merchant Category Codes) |
| `codes_reponse.csv` | Codes réponse ISO 8583 (00 = approuvée, 51 = solde insuffisant...) |
| `transactions.csv` | ~300 000 transactions sur 12 mois |
| `declarations_fraude.csv` | Fraudes déclarées après coup (réclamation porteur, monitoring) |

Réalisme simulé : saisonnalité (été, fin d'année), effet jour de paie, profil horaire, GAB défaillants,
pannes d'une banque émettrice, cartes expirées, plafonds, paiements à l'étranger, et 4 scénarios de fraude :
carte clonée à l'étranger, test de carte, retraits en rafale, montant anormal.
