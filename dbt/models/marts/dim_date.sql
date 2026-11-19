-- Dimension DATE : le calendrier (une ligne par jour).
-- Elle n'existe pas dans les données brutes : on la fabrique avec generate_series.
with bornes as (
    select
        min(date_transaction) as date_min,
        max(date_transaction) as date_max
    from {{ ref('stg_transactions') }}
),

jours as (
    select generate_series(date_min, date_max, interval '1 day')::date as date_jour
    from bornes
)

select
    to_char(date_jour, 'YYYYMMDD')::int                    as date_key,     -- clé : 20260312
    date_jour,
    extract(year    from date_jour)::int                   as annee,
    extract(quarter from date_jour)::int                   as trimestre,
    extract(month   from date_jour)::int                   as mois,
    (array['Janvier','Février','Mars','Avril','Mai','Juin','Juillet',
           'Août','Septembre','Octobre','Novembre','Décembre'])
        [extract(month from date_jour)::int]               as nom_mois,
    to_char(date_jour, 'YYYY-MM')                          as annee_mois,
    extract(day     from date_jour)::int                   as jour_du_mois,
    extract(isodow  from date_jour)::int                   as jour_semaine,  -- 1 = lundi
    (array['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche'])
        [extract(isodow from date_jour)::int]              as nom_jour,
    extract(isodow  from date_jour) in (6, 7)              as est_weekend,
    extract(day     from date_jour) >= 25                  as est_fin_de_mois  -- période de paie
from jours
