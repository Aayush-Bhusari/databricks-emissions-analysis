-- Do the top 10 emitting states emit more than their share of the population?
WITH state_totals AS (
  SELECT state_abbr,
         SUM(CAST(REPLACE(`GHG emissions mtons CO2e`, ',', '') AS DOUBLE)) AS emissions,
         SUM(CAST(REPLACE(population, ',', '') AS DOUBLE)) AS population
  FROM emissions_data
  GROUP BY state_abbr
),
top10 AS (
  SELECT *
  FROM state_totals
  ORDER BY emissions DESC
  LIMIT 10
)
SELECT ROUND(100.0 * (SELECT SUM(emissions) FROM top10) / SUM(emissions), 1) AS top10_share_of_emissions,
       ROUND(100.0 * (SELECT SUM(population) FROM top10) / SUM(population), 1) AS top10_share_of_population
FROM state_totals
