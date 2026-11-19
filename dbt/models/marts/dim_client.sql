-- Dimension CLIENT : qui paie ?
select
    c.client_id,
    c.sexe,
    c.date_naissance,
    date_part('year', age(date '2026-10-31', c.date_naissance))::int as age,
    case
        when date_part('year', age(date '2026-10-31', c.date_naissance)) < 25 then '18-24'
        when date_part('year', age(date '2026-10-31', c.date_naissance)) < 35 then '25-34'
        when date_part('year', age(date '2026-10-31', c.date_naissance)) < 50 then '35-49'
        when date_part('year', age(date '2026-10-31', c.date_naissance)) < 65 then '50-64'
        else '65+'
    end                                       as tranche_age,
    c.ville                                   as ville_client,
    c.segment,
    c.banque_id,
    b.nom_banque,
    c.date_entree_relation
from {{ ref('stg_clients') }} c
left join {{ ref('stg_banques') }} b on b.banque_id = c.banque_id
