-- Table de FAITS : le cœur de l'étoile. Une ligne par transaction.
-- Elle contient les clés vers chaque dimension + les mesures (montants, indicateurs).
with transactions as (
    select * from {{ ref('stg_transactions') }}
),

cartes as (
    select carte_id, client_id from {{ ref('stg_cartes') }}
),

reponses as (
    select code_reponse, est_approuvee from {{ ref('stg_codes_reponse') }}
),

fraudes as (
    select transaction_id, type_fraude, mode_detection, date_declaration
    from {{ ref('stg_declarations_fraude') }}
)

select
    -- Identifiant de la transaction
    t.transaction_id,

    -- Clés vers les dimensions (les "branches" de l'étoile)
    to_char(t.date_transaction, 'YYYYMMDD')::int  as date_key,      -- -> dim_date
    t.carte_id,                                                     -- -> dim_carte
    ca.client_id,                                                   -- -> dim_client
    t.commercant_id,                                                -- -> dim_commercant
    t.terminal_id,                                                  -- -> dim_terminal
    t.code_reponse,                                                 -- -> dim_code_reponse

    -- Contexte simple gardé directement dans le fait
    t.date_heure,
    t.heure,
    t.canal,
    t.type_transaction,
    t.pays,
    t.ville_transaction,
    t.est_etranger,
    t.devise,

    -- Mesures (les chiffres)
    t.montant,
    r.est_approuvee,
    case when r.est_approuvee then t.montant else 0 end  as montant_approuve,

    -- Fraude (connue après coup : sert pour l'analyse et pour entraîner le ML)
    (f.transaction_id is not null)                      as est_fraude,
    f.type_fraude,
    f.mode_detection,
    f.date_declaration
from transactions t
left join cartes   ca on ca.carte_id      = t.carte_id
left join reponses r  on r.code_reponse   = t.code_reponse
left join fraudes  f  on f.transaction_id = t.transaction_id
