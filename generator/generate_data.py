"""
Générateur de données monétiques synthétiques.

Il simule ce qu'on extrairait du système d'information d'une banque :
  - banques, clients, cartes, commerçants, terminaux (GAB / TPE)
  - transactions (paiements, retraits, achats en ligne) avec leurs codes réponse
  - fraudes cachées dans les transactions + fichier des déclarations de fraude

Usage :
    python generator/generate_data.py                   # taille par défaut
    python generator/generate_data.py --transactions 50000 --sortie data/raw
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from referentiels import (
    BANQUES, CODES_REPONSE, EFFET_JOUR, EFFET_MOIS, GAMMES, MCC, MONTANTS_GAB,
    NOMS_ENSEIGNES, PAYS_ETRANGERS, POIDS_GAB, PROFIL_HORAIRE, VILLES,
)

DEBUT = pd.Timestamp("2025-11-01")
FIN = pd.Timestamp("2026-10-31 23:59:59")


def normaliser(poids):
    poids = np.asarray(poids, dtype=float)
    return poids / poids.sum()


def dates_aleatoires(rng, debut, fin, n):
    """n dates (sans heure) tirées au hasard entre debut et fin."""
    debut, fin = pd.Timestamp(debut), pd.Timestamp(fin)
    jours = rng.integers(0, (fin - debut).days + 1, n)
    return debut + pd.to_timedelta(jours, unit="D")


# ---------------------------------------------------------------------------
# 1. Référentiels : banques, MCC, codes réponse
# ---------------------------------------------------------------------------
def generer_banques():
    return pd.DataFrame(
        [(b, nom, f"{i + 1:03d}") for i, (b, nom, _) in enumerate(BANQUES)],
        columns=["banque_id", "nom_banque", "code_banque"],
    )


def generer_mcc():
    return pd.DataFrame(
        [(m, lib) for m, lib, *_ in MCC], columns=["mcc", "libelle_mcc"]
    )


def generer_codes_reponse():
    df = pd.DataFrame(CODES_REPONSE, columns=["code_reponse", "libelle", "categorie"])
    df["est_approuvee"] = df["code_reponse"] == "00"
    return df


# ---------------------------------------------------------------------------
# 2. Clients et cartes
# ---------------------------------------------------------------------------
def generer_clients(rng, n):
    villes = list(VILLES)
    banque_ids = [b[0] for b in BANQUES]
    return pd.DataFrame({
        "client_id": [f"CL{i:06d}" for i in range(1, n + 1)],
        "sexe": rng.choice(["F", "M"], n),
        "date_naissance": dates_aleatoires(rng, "1950-01-01", "2006-12-31", n),
        "ville": rng.choice(villes, n, p=normaliser([v[2] for v in VILLES.values()])),
        "segment": rng.choice(["Particulier", "Premium", "Professionnel"], n, p=[0.75, 0.15, 0.10]),
        "banque_id": rng.choice(banque_ids, n, p=normaliser([b[2] for b in BANQUES])),
        "date_entree_relation": dates_aleatoires(rng, "2005-01-01", "2025-06-30", n),
    })


def generer_cartes(rng, clients):
    # 1 carte par client, 20 % des clients en ont 2
    nb = 1 + (rng.random(len(clients)) < 0.20)
    cl = clients.loc[clients.index.repeat(nb)].reset_index(drop=True)
    n = len(cl)

    # La gamme dépend du segment du client
    gamme = np.where(
        cl["segment"] == "Premium", rng.choice(["Gold", "Platinum"], n, p=[0.6, 0.4]),
        np.where(cl["segment"] == "Professionnel", "Business",
                 rng.choice(["Classic", "Gold"], n, p=[0.88, 0.12])))
    reseau = rng.choice(["Visa", "Mastercard"], n, p=[0.55, 0.45])
    prefixe = np.where(reseau == "Visa", "4", "5")
    numero = [f"{p}{rng.integers(100, 999)} **** **** {rng.integers(0, 9999):04d}" for p in prefixe]

    # 99 % des cartes valides sur toute la période, 1 % expirent pendant la période
    emission = dates_aleatoires(rng, "2022-11-01", "2026-06-30", n)
    vieilles = rng.random(n) < 0.01
    emission = emission.where(~vieilles, dates_aleatoires(rng, "2021-11-01", "2022-10-15", n))
    expiration = emission + pd.DateOffset(years=4)

    cartes = pd.DataFrame({
        "carte_id": [f"CA{i:07d}" for i in range(1, n + 1)],
        "numero_masque": numero,
        "client_id": cl["client_id"],
        "banque_emettrice_id": cl["banque_id"],
        "reseau": reseau,
        "gamme": gamme,
        "plafond_retrait_jour": [GAMMES[g][0] for g in gamme],
        "plafond_paiement_mois": [GAMMES[g][1] for g in gamme],
        "date_emission": emission,
        "date_expiration": expiration,
    })
    cartes["statut"] = np.where(cartes["date_expiration"] <= FIN, "EXPIREE", "ACTIVE")
    return cartes


# ---------------------------------------------------------------------------
# 3. Commerçants et terminaux
# ---------------------------------------------------------------------------
def generer_commercants(rng, n):
    villes = list(VILLES)
    idx_mcc = rng.choice(len(MCC), n, p=normaliser([m[4] for m in MCC]))
    ecom_possible = np.array([MCC[i][5] for i in idx_mcc])
    est_ecom = ecom_possible & (rng.random(n) < 0.30)
    noms = [f"{MCC[i][2]} {rng.choice(NOMS_ENSEIGNES)}" for i in idx_mcc]
    return pd.DataFrame({
        "commercant_id": [f"CO{i:05d}" for i in range(1, n + 1)],
        "raison_sociale": [f"{nom} {k:04d}" for k, nom in enumerate(noms, 1)],
        "mcc": [MCC[i][0] for i in idx_mcc],
        "ville": rng.choice(villes, n, p=normaliser([v[2] for v in VILLES.values()])),
        "banque_acquereur_id": rng.choice([b[0] for b in BANQUES], n, p=normaliser([b[2] for b in BANQUES])),
        "est_ecommerce": est_ecom,
        "date_affiliation": dates_aleatoires(rng, "2010-01-01", "2025-06-30", n),
    })


def generer_terminaux(rng, commercants, nb_gab):
    villes = list(VILLES)
    lignes = []

    # TPE : 1 à 3 par commerçant physique
    physiques = commercants[~commercants["est_ecommerce"]]
    for _, c in physiques.iterrows():
        for _ in range(rng.choice([1, 2, 3], p=[0.7, 0.2, 0.1])):
            lignes.append(("TPE", c["commercant_id"], c["banque_acquereur_id"], c["ville"],
                           rng.choice(["Ingenico Move/5000", "Verifone V200c", "PAX A920"])))

    # GAB : au moins 1 par ville, le reste réparti selon le poids des villes
    villes_gab = villes + list(rng.choice(villes, nb_gab - len(villes),
                                          p=normaliser([v[2] for v in VILLES.values()])))
    banques_gab = rng.choice([b[0] for b in BANQUES], nb_gab, p=normaliser([b[2] for b in BANQUES]))
    for v, b in zip(villes_gab, banques_gab):
        lignes.append(("GAB", None, b, v, rng.choice(["NCR SelfServ 80", "Diebold DN200", "Hyosung MX8800"])))

    t = pd.DataFrame(lignes, columns=["type_terminal", "commercant_id", "banque_id", "ville", "modele"])
    t.insert(0, "terminal_id", [f"{'G' if ty == 'GAB' else 'T'}{i:06d}"
                                for i, ty in enumerate(t["type_terminal"], 1)])
    lat = t["ville"].map(lambda v: VILLES[v][0])
    lon = t["ville"].map(lambda v: VILLES[v][1])
    t["latitude"] = (lat + rng.normal(0, 0.03, len(t))).round(5)
    t["longitude"] = (lon + rng.normal(0, 0.03, len(t))).round(5)
    t["date_installation"] = dates_aleatoires(rng, "2015-01-01", "2025-06-30", len(t))
    return t


# ---------------------------------------------------------------------------
# 4. Transactions normales
# ---------------------------------------------------------------------------
def tirer_horodatages(rng, n):
    """Tire n dates/heures en respectant saisonnalité, jour de semaine, jour de paie, heure."""
    jours = pd.date_range(DEBUT.normalize(), FIN.normalize(), freq="D")
    poids = np.array([EFFET_JOUR[d.weekday()] * EFFET_MOIS[d.month - 1] for d in jours])
    poids *= np.where((jours.day >= 25) | (jours.day <= 3), 1.30, 1.0)  # effet "jour de paie"
    poids *= np.linspace(1.0, 1.10, len(jours))                         # croissance +10 % sur l'année
    j = rng.choice(len(jours), n, p=normaliser(poids))
    h = rng.choice(24, n, p=normaliser(PROFIL_HORAIRE))
    secondes = h * 3600 + rng.integers(0, 3600, n)
    return jours.values[j] + secondes.astype("timedelta64[s]")


def generer_transactions(rng, n, clients, cartes, commercants, terminaux):
    villes = list(VILLES)
    poids_villes = normaliser([v[2] for v in VILLES.values()])
    ts = tirer_horodatages(rng, n)

    # --- Carte utilisée : certaines cartes sont beaucoup plus actives que d'autres
    activite = rng.gamma(1.5, 1.0, len(cartes))
    carte_idx = rng.choice(len(cartes), n, p=normaliser(activite))
    emission = cartes["date_emission"].values
    # une carte ne peut pas être utilisée avant sa date d'émission -> on prend une carte ancienne
    anciennes = np.flatnonzero(emission <= DEBUT.to_datetime64())
    mauvais = ts < emission[carte_idx]
    carte_idx[mauvais] = rng.choice(anciennes, mauvais.sum())

    ville_client = cartes["client_id"].map(clients.set_index("client_id")["ville"]).values
    gamme = cartes["gamme"].values[carte_idx]

    # --- Canal et ville de la transaction (85 % dans la ville du client)
    canal = rng.choice(["TPE", "GAB", "E-COMMERCE"], n, p=[0.55, 0.30, 0.15])
    ville_tx = np.where(rng.random(n) < 0.85, ville_client[carte_idx],
                        rng.choice(villes, n, p=poids_villes))

    terminal_id = np.full(n, None, dtype=object)
    commercant_id = np.full(n, None, dtype=object)

    # Popularité : certains terminaux / commerçants attirent plus de clients
    terminaux = terminaux.assign(popularite=rng.gamma(1.2, 1.0, len(terminaux)))
    for v in villes:
        for type_t in ("TPE", "GAB"):
            m = (ville_tx == v) & (canal == type_t)
            pool = terminaux[(terminaux["ville"] == v) & (terminaux["type_terminal"] == type_t)]
            if m.sum() == 0 or pool.empty:
                continue
            i = rng.choice(len(pool), m.sum(), p=normaliser(pool["popularite"]))
            terminal_id[m] = pool["terminal_id"].values[i]
            if type_t == "TPE":
                commercant_id[m] = pool["commercant_id"].values[i]

    m = canal == "E-COMMERCE"
    ecom = commercants[commercants["est_ecommerce"]]
    i = rng.choice(len(ecom), m.sum(), p=normaliser(rng.gamma(1.2, 1.0, len(ecom))))
    commercant_id[m] = ecom["commercant_id"].values[i]
    ville_tx[m] = None

    # --- Paiements à l'étranger légitimes (voyages) : 1 % des paiements TPE
    pays = np.full(n, "MA", dtype=object)
    etranger = (canal == "TPE") & (rng.random(n) < 0.01)
    pays[etranger] = rng.choice(PAYS_ETRANGERS, etranger.sum())
    terminal_id[etranger] = None
    commercant_id[etranger] = None
    ville_tx[etranger] = None

    # --- Montants
    mcc_par_commercant = commercants.set_index("commercant_id")["mcc"]
    moyenne_mcc = {m_[0]: m_[3] for m_ in MCC}
    mcc_tx = pd.Series(commercant_id).map(mcc_par_commercant)
    moyenne = mcc_tx.map(moyenne_mcc).fillna(800).values  # 800 MAD pour l'étranger
    mult = np.array([GAMMES[g][2] for g in gamme])
    sigma = 0.6
    montant = moyenne * mult * np.exp(rng.normal(0, sigma, n) - sigma ** 2 / 2)
    gab = canal == "GAB"
    montant[gab] = rng.choice(MONTANTS_GAB, gab.sum(), p=POIDS_GAB)
    montant = np.maximum(montant, 5).round(2)

    type_tx = np.select([canal == "GAB", canal == "E-COMMERCE"], ["RETRAIT", "ACHAT_EN_LIGNE"], "ACHAT")

    # --- Codes réponse
    code = np.full(n, "00", dtype=object)
    u = rng.random(n)
    code[u < 0.020] = "51"
    code[(u >= 0.020) & (u < 0.028) & (canal != "E-COMMERCE")] = "55"
    code[(u >= 0.028) & (u < 0.033)] = "05"
    code[(u >= 0.033) & (u < 0.035)] = "14"
    code[(u >= 0.035) & (u < 0.037)] = "91"

    plaf_retrait = cartes["plafond_retrait_jour"].values[carte_idx]
    plaf_paiement = cartes["plafond_paiement_mois"].values[carte_idx]
    code[(gab & (montant > plaf_retrait)) | (~gab & (montant > plaf_paiement))] = "61"

    # GAB défaillants : 6 % des GAB ont un taux d'incident de 15 %
    gabs = terminaux.loc[terminaux["type_terminal"] == "GAB", "terminal_id"].values
    defaillants = set(rng.choice(gabs, int(len(gabs) * 0.06), replace=False))
    sur_defaillant = np.array([t in defaillants for t in terminal_id])
    code[sur_defaillant & (rng.random(n) < 0.15)] = "96"

    # Incidents chez une banque émettrice : 2 pannes de 3 heures
    banque_carte = cartes["banque_emettrice_id"].values[carte_idx]
    for _ in range(2):
        debut = np.datetime64(DEBUT) + np.timedelta64(int(rng.integers(0, 360)), "D") \
            + np.timedelta64(int(rng.integers(9, 18)), "h")
        b = rng.choice([x[0] for x in BANQUES])
        panne = (banque_carte == b) & (ts >= debut) & (ts < debut + np.timedelta64(3, "h"))
        code[panne] = "91"

    # Carte expirée (toujours prioritaire)
    code[ts > cartes["date_expiration"].values[carte_idx]] = "54"

    return pd.DataFrame({
        "date_heure": ts,
        "carte_id": cartes["carte_id"].values[carte_idx],
        "terminal_id": terminal_id,
        "commercant_id": commercant_id,
        "canal": canal,
        "type_transaction": type_tx,
        "montant": montant,
        "devise": "MAD",
        "pays": pays,
        "ville": ville_tx,
        "code_reponse": code,
        "_scenario_fraude": None,
    })


# ---------------------------------------------------------------------------
# 5. Fraudes injectées
# ---------------------------------------------------------------------------
def generer_fraudes(rng, cartes, commercants, terminaux, taux_cartes):
    """Choisit des cartes compromises et crée des transactions frauduleuses selon 4 scénarios."""
    actives = cartes[(cartes["date_emission"] <= DEBUT) & (cartes["statut"] == "ACTIVE")]
    nb = max(4, int(len(cartes) * taux_cartes))
    compromises = actives.sample(nb, random_state=int(rng.integers(1e9)))
    ecom = commercants[commercants["est_ecommerce"]]
    ecom_cher = ecom[ecom["mcc"].isin(["5732", "4511"])]
    gabs = terminaux[terminaux["type_terminal"] == "GAB"]
    scenarios = ["CARTE_CLONEE_ETRANGER", "TEST_DE_CARTE", "RETRAITS_EN_RAFALE", "MONTANT_ANORMAL"]

    lignes = []

    def ajouter(ts, carte, terminal, commercant, canal, type_tx, montant, pays, ville, code, scen):
        lignes.append((ts, carte, terminal, commercant, canal, type_tx, round(float(montant), 2),
                       "MAD", pays, ville, code, scen))

    for _, c in compromises.iterrows():
        scen = rng.choice(scenarios)
        t0 = DEBUT + pd.Timedelta(days=int(rng.integers(0, 355)), seconds=int(rng.integers(0, 86400)))

        if scen == "CARTE_CLONEE_ETRANGER":
            # Achats chers à l'étranger, la nuit, en 1-2 jours
            p = rng.choice(PAYS_ETRANGERS)
            for k in range(rng.integers(3, 9)):
                ts = t0.normalize() + pd.Timedelta(days=int(k // 4), hours=int(rng.integers(0, 6)),
                                                   minutes=int(rng.integers(0, 60)))
                code = "59" if rng.random() < 0.2 else "00"
                ajouter(ts, c.carte_id, None, None, "TPE", "ACHAT", rng.uniform(1500, 12000), p, None, code, scen)

        elif scen == "TEST_DE_CARTE":
            # Rafale de petits achats en ligne pour "tester" la carte, puis gros achats
            m = ecom.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
            ts = t0
            for _ in range(rng.integers(10, 26)):
                ts += pd.Timedelta(seconds=int(rng.integers(20, 120)))
                code = "05" if rng.random() < 0.6 else "00"
                ajouter(ts, c.carte_id, None, m.commercant_id, "E-COMMERCE", "ACHAT_EN_LIGNE",
                        rng.uniform(1, 20), "MA", None, code, scen)
            for _ in range(rng.integers(1, 3)):
                ts += pd.Timedelta(minutes=int(rng.integers(5, 60)))
                g = ecom_cher.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                ajouter(ts, c.carte_id, None, g.commercant_id, "E-COMMERCE", "ACHAT_EN_LIGNE",
                        rng.uniform(3000, 12000), "MA", None, "00", scen)

        elif scen == "RETRAITS_EN_RAFALE":
            # Retraits max sur plusieurs GAB d'une même ville en moins de 2 h
            v = rng.choice(gabs["ville"].unique())
            pool = gabs[gabs["ville"] == v]
            ts, cumul = t0, 0
            for _ in range(rng.integers(4, 9)):
                ts += pd.Timedelta(minutes=int(rng.integers(5, 20)))
                g = pool.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                cumul += 2000
                code = "61" if cumul > c.plafond_retrait_jour else "00"
                ajouter(ts, c.carte_id, g.terminal_id, None, "GAB", "RETRAIT", 2000, "MA", v, code, scen)

        else:  # MONTANT_ANORMAL
            for _ in range(rng.integers(1, 3)):
                g = ecom_cher.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
                montant = rng.uniform(15000, 40000)
                code = "61" if montant > c.plafond_paiement_mois else "00"
                ajouter(t0, c.carte_id, None, g.commercant_id, "E-COMMERCE", "ACHAT_EN_LIGNE",
                        montant, "MA", None, code, scen)
                t0 += pd.Timedelta(minutes=int(rng.integers(2, 30)))

    colonnes = ["date_heure", "carte_id", "terminal_id", "commercant_id", "canal", "type_transaction",
                "montant", "devise", "pays", "ville", "code_reponse", "_scenario_fraude"]
    return pd.DataFrame(lignes, columns=colonnes), compromises["carte_id"]


def generer_declarations(rng, tx):
    """Une fraude n'est connue qu'après coup : réclamation du client ou alerte du monitoring."""
    f = tx[tx["_scenario_fraude"].notna()].copy()
    delai = pd.to_timedelta(rng.integers(1, 30, len(f)), unit="D")
    mode = np.where(f["code_reponse"] == "59", "Bloquée en temps réel",
                    rng.choice(["Réclamation porteur", "Alerte monitoring"], len(f), p=[0.65, 0.35]))
    return pd.DataFrame({
        "transaction_id": f["transaction_id"].values,
        "date_declaration": (f["date_heure"] + delai).dt.normalize().values,
        "type_fraude": f["_scenario_fraude"].values,
        "mode_detection": mode,
    })


# ---------------------------------------------------------------------------
# Programme principal
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Génère des données monétiques synthétiques.")
    parser.add_argument("--transactions", type=int, default=300_000)
    parser.add_argument("--clients", type=int, default=5_000)
    parser.add_argument("--commercants", type=int, default=1_500)
    parser.add_argument("--gab", type=int, default=400)
    parser.add_argument("--taux-cartes-fraudees", type=float, default=0.015)
    parser.add_argument("--seed", type=int, default=42, help="graine : mêmes paramètres = mêmes données")
    parser.add_argument("--sortie", default=str(Path(__file__).resolve().parent.parent / "data" / "raw"))
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)

    print("1/5 Référentiels...")
    banques, mcc, codes = generer_banques(), generer_mcc(), generer_codes_reponse()
    print("2/5 Clients et cartes...")
    clients = generer_clients(rng, args.clients)
    cartes = generer_cartes(rng, clients)
    print("3/5 Commerçants et terminaux...")
    commercants = generer_commercants(rng, args.commercants)
    terminaux = generer_terminaux(rng, commercants, args.gab)
    print("4/5 Transactions...")
    tx = generer_transactions(rng, args.transactions, clients, cartes, commercants, terminaux)
    print("5/5 Fraudes...")
    fraudes, cartes_compromises = generer_fraudes(rng, cartes, commercants, terminaux, args.taux_cartes_fraudees)
    cartes.loc[cartes["carte_id"].isin(cartes_compromises), "statut"] = "OPPOSITION"

    tx = pd.concat([tx, fraudes], ignore_index=True)
    tx["date_heure"] = pd.to_datetime(tx["date_heure"])
    tx = tx.sort_values("date_heure", kind="stable").reset_index(drop=True)
    tx.insert(0, "transaction_id", [f"TX{i:010d}" for i in range(1, len(tx) + 1)])
    declarations = generer_declarations(rng, tx)
    tx = tx.drop(columns="_scenario_fraude")  # le "vrai" système ne sait pas quelles transactions sont frauduleuses

    fichiers = {
        "banques": banques, "mcc": mcc, "codes_reponse": codes, "clients": clients,
        "cartes": cartes, "commercants": commercants, "terminaux": terminaux,
        "transactions": tx, "declarations_fraude": declarations,
    }
    for nom, df in fichiers.items():
        df.to_csv(sortie / f"{nom}.csv", index=False, encoding="utf-8")

    print(f"\nFichiers écrits dans {sortie}")
    for nom, df in fichiers.items():
        print(f"  {nom + '.csv':<26}{len(df):>10,} lignes".replace(",", " "))
    approuvees = (tx["code_reponse"] == "00").mean()
    print(f"\nTaux d'approbation : {approuvees:.1%}")
    print(f"Transactions frauduleuses : {len(declarations)} ({len(declarations) / len(tx):.2%})")


if __name__ == "__main__":
    main()
