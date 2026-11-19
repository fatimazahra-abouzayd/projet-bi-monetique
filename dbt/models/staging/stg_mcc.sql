-- Catégories de commerçants (MCC).
select
    mcc,
    trim(libelle_mcc) as libelle_mcc
from {{ source('raw', 'mcc') }}
