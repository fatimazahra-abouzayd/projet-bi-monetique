-- =====================================================================
-- Couche RAW (brute) : copie fidèle des fichiers sources, sans transformation.
-- Ce script est exécuté automatiquement au premier démarrage de PostgreSQL.
-- Les couches "staging" et "marts" (modèle en étoile) seront créées par dbt.
-- =====================================================================

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS analytics;   -- futur espace de travail de dbt

-- Chaque table a une colonne _loaded_at : date/heure du chargement (traçabilité).

CREATE TABLE IF NOT EXISTS raw.banques (
    banque_id     TEXT,
    nom_banque    TEXT,
    code_banque   TEXT,
    _loaded_at    TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.mcc (
    mcc           TEXT,
    libelle_mcc   TEXT,
    _loaded_at    TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.codes_reponse (
    code_reponse  TEXT,
    libelle       TEXT,
    categorie     TEXT,
    est_approuvee BOOLEAN,
    _loaded_at    TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.clients (
    client_id             TEXT,
    sexe                  TEXT,
    date_naissance        DATE,
    ville                 TEXT,
    segment               TEXT,
    banque_id             TEXT,
    date_entree_relation  DATE,
    _loaded_at            TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.cartes (
    carte_id              TEXT,
    numero_masque         TEXT,
    client_id             TEXT,
    banque_emettrice_id   TEXT,
    reseau                TEXT,
    gamme                 TEXT,
    plafond_retrait_jour  INTEGER,
    plafond_paiement_mois INTEGER,
    date_emission         DATE,
    date_expiration       DATE,
    statut                TEXT,
    _loaded_at            TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.commercants (
    commercant_id         TEXT,
    raison_sociale        TEXT,
    mcc                   TEXT,
    ville                 TEXT,
    banque_acquereur_id   TEXT,
    est_ecommerce         BOOLEAN,
    date_affiliation      DATE,
    _loaded_at            TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.terminaux (
    terminal_id           TEXT,
    type_terminal         TEXT,
    commercant_id         TEXT,
    banque_id             TEXT,
    ville                 TEXT,
    modele                TEXT,
    latitude              NUMERIC(9, 5),
    longitude             NUMERIC(9, 5),
    date_installation     DATE,
    _loaded_at            TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.transactions (
    transaction_id        TEXT,
    date_heure            TIMESTAMP,
    carte_id              TEXT,
    terminal_id           TEXT,
    commercant_id         TEXT,
    canal                 TEXT,
    type_transaction      TEXT,
    montant               NUMERIC(12, 2),
    devise                TEXT,
    pays                  TEXT,
    ville                 TEXT,
    code_reponse          TEXT,
    _loaded_at            TIMESTAMP DEFAULT now()
);

CREATE TABLE IF NOT EXISTS raw.declarations_fraude (
    transaction_id        TEXT,
    date_declaration      DATE,
    type_fraude           TEXT,
    mode_detection        TEXT,
    _loaded_at            TIMESTAMP DEFAULT now()
);
