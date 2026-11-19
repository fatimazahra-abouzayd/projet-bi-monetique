-- Commerçants affiliés.
select
    commercant_id,
    trim(raison_sociale)  as raison_sociale,
    mcc,
    ville,
    banque_acquereur_id,
    est_ecommerce,
    date_affiliation
from {{ source('raw', 'commercants') }}
