-- Fraudes déclarées après coup (c'est notre "vérité" pour le Machine Learning).
select
    transaction_id,
    date_declaration,
    type_fraude,
    mode_detection
from {{ source('raw', 'declarations_fraude') }}
