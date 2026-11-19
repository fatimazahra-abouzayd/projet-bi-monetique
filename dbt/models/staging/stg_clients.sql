-- Clients : on traduit le sexe en clair et on prépare l'âge.
select
    client_id,
    case sexe when 'F' then 'Femme' when 'M' then 'Homme' else 'Inconnu' end as sexe,
    date_naissance,
    ville,
    segment,
    banque_id,
    date_entree_relation
from {{ source('raw', 'clients') }}
