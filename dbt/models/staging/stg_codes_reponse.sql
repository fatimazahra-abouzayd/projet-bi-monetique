-- Codes réponse ISO 8583 : on ajoute un libellé lisible pour la catégorie.
select
    code_reponse,
    libelle                    as libelle_reponse,
    categorie                  as categorie_reponse,
    est_approuvee,
    case
        when categorie = 'APPROUVEE'          then 'Approuvée'
        when categorie = 'INCIDENT_TECHNIQUE' then 'Refus technique'
        else 'Refus métier'
    end                        as famille_reponse
from {{ source('raw', 'codes_reponse') }}
