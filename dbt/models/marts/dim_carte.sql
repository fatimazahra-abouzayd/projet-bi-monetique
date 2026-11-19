-- Dimension CARTE : avec quelle carte ?
select
    ca.carte_id,
    ca.numero_masque,
    ca.client_id,
    ca.reseau,                                  -- Visa / Mastercard
    ca.gamme,                                   -- Classic, Gold, Platinum, Business
    ca.plafond_retrait_jour,
    ca.plafond_paiement_mois,
    ca.date_emission,
    ca.date_expiration,
    ca.statut_carte,
    ca.banque_emettrice_id,
    b.nom_banque                                as banque_emettrice
from {{ ref('stg_cartes') }} ca
left join {{ ref('stg_banques') }} b on b.banque_id = ca.banque_emettrice_id
