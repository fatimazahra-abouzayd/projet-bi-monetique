-- Banques : on garde les colonnes utiles et on nettoie les espaces.
select
    banque_id,
    trim(nom_banque)  as nom_banque,
    code_banque
from {{ source('raw', 'banques') }}
