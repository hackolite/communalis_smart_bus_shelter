-- Le végétal rafraîchit-il ? (moyenne des écarts horaires)
SELECT COUNT(*) AS heures_comparees, ROUND(AVG(delta_temp_c),2) AS delta_t_moyen, ROUND(AVG(delta_pm25),2) AS delta_pm25_moyen
FROM v_effet_vegetal;

-- De combien la pluie ralentit-elle le bus ?
SELECT * FROM v_coeff_pluie ORDER BY coeff_retard;
