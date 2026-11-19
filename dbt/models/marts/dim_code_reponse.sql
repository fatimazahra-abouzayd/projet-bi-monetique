-- Dimension CODE RÉPONSE : quel résultat ? (acceptée, refusée et pourquoi)
select
    code_reponse,
    libelle_reponse,
    categorie_reponse,
    famille_reponse,
    est_approuvee
from {{ ref('stg_codes_reponse') }}
