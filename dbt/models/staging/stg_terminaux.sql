-- Terminaux : GAB (retraits d'espèces) et TPE (paiements en magasin).
select
    terminal_id,
    type_terminal,
    commercant_id,           -- vide pour les GAB (ils appartiennent à une banque)
    banque_id,
    ville,
    modele,
    latitude::float          as latitude,
    longitude::float         as longitude,
    date_installation
from {{ source('raw', 'terminaux') }}
