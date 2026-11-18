"""
Référentiels (données de référence) utilisés par le générateur.

Un "référentiel" = une liste de valeurs fixes qui décrit le métier :
les villes, les banques, les catégories de commerçants (MCC), les codes réponse...
Toutes les banques et enseignes sont FICTIVES.
"""

# Villes : (latitude, longitude, poids = part de l'activité)
VILLES = {
    "Casablanca": (33.5731, -7.5898, 0.30),
    "Rabat":      (34.0209, -6.8416, 0.12),
    "Marrakech":  (31.6295, -7.9811, 0.10),
    "Fès":        (34.0331, -5.0003, 0.09),
    "Tanger":     (35.7595, -5.8340, 0.09),
    "Agadir":     (30.4278, -9.5981, 0.07),
    "Meknès":     (33.8935, -5.5473, 0.06),
    "Oujda":      (34.6814, -1.9086, 0.05),
    "Kénitra":    (34.2610, -6.5802, 0.05),
    "Tétouan":    (35.5889, -5.3626, 0.04),
    "Laâyoune":   (27.1253, -13.1625, 0.03),
}

# Banques fictives : (id, nom, part de marché)
BANQUES = [
    ("BQ01", "Banque Atlas", 0.26),
    ("BQ02", "Crédit Océan", 0.22),
    ("BQ03", "Banque Médina", 0.18),
    ("BQ04", "Banque du Sahara", 0.14),
    ("BQ05", "Union Bancaire du Rif", 0.12),
    ("BQ06", "Banque Argane", 0.08),
]

# MCC = Merchant Category Code : code à 4 chiffres qui dit "quel type de commerce".
# (mcc, libellé, préfixe du nom, montant moyen en MAD, poids, peut être e-commerce)
MCC = [
    ("5411", "Supermarchés", "Supermarché", 350, 0.20, False),
    ("5812", "Restaurants", "Restaurant", 250, 0.15, False),
    ("5541", "Stations-service", "Station", 300, 0.10, False),
    ("5912", "Pharmacies", "Pharmacie", 180, 0.10, False),
    ("5651", "Habillement", "Boutique", 600, 0.10, True),
    ("5732", "Électronique", "Électro", 2500, 0.06, True),
    ("4511", "Compagnies aériennes", "Air", 3500, 0.03, True),
    ("7011", "Hôtels", "Hôtel", 1500, 0.06, True),
    ("5311", "Grands magasins", "Grand Magasin", 700, 0.05, False),
    ("4814", "Télécommunications", "Télécom", 150, 0.05, True),
    ("5999", "Commerces divers", "Bazar", 300, 0.10, True),
]

NOMS_ENSEIGNES = [
    "Atlas", "Zitoune", "Nakhil", "Al Amal", "Yasmine", "Argan", "Andalous",
    "Majorelle", "Oasis", "Kasbah", "Riad", "Bahia", "Assafa", "Noor", "Saada",
    "Menara", "Ifrane", "Ouarzazate", "Chefchaouen", "Palmeraie",
]

# Codes réponse (norme ISO 8583) : (code, libellé, catégorie)
CODES_REPONSE = [
    ("00", "Transaction approuvée", "APPROUVEE"),
    ("05", "Ne pas honorer", "REFUS_EMETTEUR"),
    ("14", "Numéro de carte invalide", "REFUS_CARTE"),
    ("51", "Provision insuffisante", "REFUS_SOLDE"),
    ("54", "Carte expirée", "REFUS_CARTE"),
    ("55", "Code PIN erroné", "REFUS_PIN"),
    ("59", "Fraude suspectée", "REFUS_FRAUDE"),
    ("61", "Plafond dépassé", "REFUS_PLAFOND"),
    ("91", "Émetteur indisponible", "INCIDENT_TECHNIQUE"),
    ("96", "Dysfonctionnement système", "INCIDENT_TECHNIQUE"),
]

# Gamme de carte : (plafond retrait/jour, plafond paiement/mois, multiplicateur de dépense)
GAMMES = {
    "Classic":  (4000, 10000, 1.0),
    "Gold":     (10000, 30000, 1.4),
    "Platinum": (20000, 60000, 1.8),
    "Business": (15000, 50000, 1.5),
}

PAYS_ETRANGERS = ["FR", "ES", "AE", "TR", "SA", "US", "GB"]

# Montants possibles au GAB (billets) et leur probabilité
MONTANTS_GAB = [100, 200, 300, 400, 500, 1000, 1500, 2000]
POIDS_GAB = [0.08, 0.20, 0.12, 0.08, 0.22, 0.18, 0.06, 0.06]

# Profil horaire : part de l'activité à chaque heure (0h -> 23h)
PROFIL_HORAIRE = [
    0.4, 0.2, 0.1, 0.1, 0.1, 0.2, 0.6, 1.5, 3.0, 4.5, 5.5, 6.5,
    7.5, 7.0, 6.0, 6.0, 6.5, 7.5, 8.5, 8.5, 7.0, 5.0, 3.0, 1.4,
]

# Effet jour de semaine (lundi -> dimanche)
EFFET_JOUR = [1.00, 0.95, 0.95, 1.00, 1.10, 1.25, 0.90]

# Saisonnalité par mois (janvier -> décembre) : été et fin d'année plus actifs
EFFET_MOIS = [0.92, 0.90, 0.97, 1.00, 1.00, 1.05, 1.20, 1.22, 1.05, 1.00, 1.00, 1.15]
