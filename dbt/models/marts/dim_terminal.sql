-- Dimension TERMINAL : sur quel appareil ? (GAB ou TPE)
select
    t.terminal_id,
    t.type_terminal,
    t.commercant_id,
    t.banque_id,
    b.nom_banque,
    t.ville                                     as ville_terminal,
    t.modele,
    t.latitude,
    t.longitude,
    t.date_installation
from {{ ref('stg_terminaux') }} t
left join {{ ref('stg_banques') }} b on b.banque_id = t.banque_id
