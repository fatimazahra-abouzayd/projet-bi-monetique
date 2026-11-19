-- Transactions : une ligne par demande d'autorisation.
-- On découpe la date/heure et on ajoute des indicateurs simples (vrai / faux).
select
    transaction_id,
    date_heure,
    date_heure::date                     as date_transaction,
    extract(hour from date_heure)::int   as heure,
    carte_id,
    terminal_id,                         -- vide pour l'e-commerce et les paiements à l'étranger
    commercant_id,                       -- vide pour les retraits GAB et les paiements à l'étranger
    canal,                               -- TPE, GAB ou E-COMMERCE
    type_transaction,
    montant,
    devise,
    pays,
    coalesce(ville, 'Inconnue')          as ville_transaction,
    (pays <> 'MA')                       as est_etranger,
    code_reponse
from {{ source('raw', 'transactions') }}
