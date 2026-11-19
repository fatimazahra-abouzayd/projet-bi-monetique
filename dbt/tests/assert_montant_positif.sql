-- Test "maison" : un montant doit toujours être strictement positif.
-- Le test RÉUSSIT si cette requête ne renvoie AUCUNE ligne.
select transaction_id, montant
from {{ ref('fct_transactions') }}
where montant <= 0
