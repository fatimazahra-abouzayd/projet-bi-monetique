-- Fraudes déclarées après coup (c'est notre "vérité" pour le Machine Learning).
-- On garde le code technique et on ajoute un libellé lisible pour les tableaux de bord.
select
    transaction_id,
    date_declaration,
    type_fraude                              as type_fraude_code,
    case type_fraude
        when 'CARTE_CLONEE_ETRANGER' then 'Carte clonée (étranger)'
        when 'TEST_DE_CARTE'         then 'Test de carte'
        when 'RETRAITS_EN_RAFALE'    then 'Retraits en rafale'
        when 'MONTANT_ANORMAL'       then 'Montant anormal'
        else type_fraude
    end                                      as type_fraude,
    case mode_detection
        when 'Réclamation porteur'   then 'Signalée par le client'
        when 'Alerte monitoring'     then 'Alerte de la banque (après coup)'
        when 'Bloquée en temps réel' then 'Bloquée pendant le paiement'
        else mode_detection
    end                                      as mode_detection
from {{ source('raw', 'declarations_fraude') }}
