-- Emissions per person for every state, highest first
SELECT state_abbr,
       SUM(CAST(REPLACE(`GHG emissions mtons CO2e`, ',', '') AS DOUBLE)) AS total_emissions,
       SUM(CAST(REPLACE(population, ',', '') AS DOUBLE)) AS total_population,
       ROUND(
         SUM(CAST(REPLACE(`GHG emissions mtons CO2e`, ',', '') AS DOUBLE))
         / SUM(CAST(REPLACE(population, ',', '') AS DOUBLE)), 2
       ) AS tons_per_person
FROM emissions_data
GROUP BY state_abbr
ORDER BY tons_per_person DESC
