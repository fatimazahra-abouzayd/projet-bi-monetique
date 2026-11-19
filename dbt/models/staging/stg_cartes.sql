-- Cartes bancaires.
select
    carte_id,
    numero_masque,
    client_id,
    banque_emettrice_id,
    reseau,
    gamme,
    plafond_retrait_jour,
    plafond_paiement_mois,
    date_emission,
    date_expiration,
    statut                       as statut_carte
from {{ source('raw', 'cartes') }}
