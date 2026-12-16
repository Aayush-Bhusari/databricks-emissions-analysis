SELECT latitude,
       longitude,
       CAST(REPLACE(`GHG emissions mtons CO2e`, ',', '') AS DOUBLE) AS Emissions
FROM emissions_data
