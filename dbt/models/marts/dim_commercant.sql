-- Dimension COMMERÇANT : chez qui ?
select
    co.commercant_id,
    co.raison_sociale,
    co.mcc,
    m.libelle_mcc                               as categorie_commercant,
    co.ville                                    as ville_commercant,
    co.est_ecommerce,
    co.banque_acquereur_id,
    b.nom_banque                                as banque_acquereur,
    co.date_affiliation
from {{ ref('stg_commercants') }} co
left join {{ ref('stg_mcc') }}     m on m.mcc = co.mcc
left join {{ ref('stg_banques') }} b on b.banque_id = co.banque_acquereur_id
