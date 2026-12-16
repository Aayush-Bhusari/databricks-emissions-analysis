# US Home Electricity Emissions by County

A Databricks SQL and Tableau analysis of modeled greenhouse gas emissions from household electricity use in all 3,142 US counties. It maps where the emissions are, rolls counties up to states, and tests a common assumption: that a few states are responsible for most of the problem.

**Interactive dashboard:** [US Home Electricity Emissions on Tableau Public](https://public.tableau.com/views/USHomeElectricityEmissions/Emissionsdashboard)

**Short answer:** they aren't. The biggest states emit roughly their share of the population. The real gap is *per person*: a typical resident of Missouri is responsible for about 7 times the home electricity emissions of a typical New Yorker, because of how much electricity homes use and how clean the local power grid is.

## Findings

| Question | Answer |
|---|---|
| Total emissions in the data | 562 million metric tons CO2e across 50 states and DC |
| Biggest emitting state | Texas, 59.0 million tons (10.5% of the total) |
| Share from the top 10 states | 50.9% of emissions, but they also hold 48.8% of the population |
| Highest per person | Missouri, 3.51 tons per person |
| Lowest per person | New York, 0.51 tons per person (California is next at 0.53) |
| US average per person | 1.77 tons |
| Biggest emitting county | Maricopa County, AZ (9.8 million tons), ahead of Los Angeles County (#6) with 2.5 times the people |

![Home electricity emissions per person, by state](dashboards/emissions_per_person_by_state.png)

**1. "A few states cause most of it" is mostly a population effect.** The top 10 states produce 50.9% of emissions and hold 48.8% of the people. Ranking by total emissions mainly ranks by size.

**2. Per person, states differ about 7 times over.** Two things drive it, and both matter about equally:

| State | Home electricity per person | Tons CO2e per MWh (grid) | Tons per person |
|---|---|---|---|
| Missouri | 4.9 MWh | 0.72 | 3.51 |
| New York | 2.0 MWh | 0.26 | 0.51 |

Missouri homes use about 2.5 times more electricity per person, and each unit of that electricity comes from a grid about 2.8 times more carbon intensive. Multiply the two and you get the 7x gap.

![Electricity use per person against grid emissions rate, by state](dashboards/usage_vs_grid_rate.png)

**3. California is the clearest example.** It has the most people of any state but ranks 7th on emissions, because both its electricity use per person and its grid's emissions rate are among the lowest in the country.

**4. Per-person rankings at county level are dominated by small rural counties.** Every county in the top 10 per person has under 43,000 residents, mostly in Nebraska and North Dakota. With small populations, per-person numbers swing a lot, so state-level comparisons are the more reliable view.

## Your questions, answered simply

**What exactly does "emissions" mean here?**
Greenhouse gases released to generate the electricity that homes use. It does not include factories, cars, natural gas heating, farms or power used by businesses. I confirmed this from the data itself: in every county, the emissions value equals household electricity use multiplied by one of 28 fixed rates, one per regional power grid.

**Is this all US emissions?**
No. 562 million tons is under a tenth of total US greenhouse gas emissions. This is one slice: home electricity.

**Is this real measured data?**
It's modeled. NREL estimated each county's electricity use and applied grid emission rates. That makes it good for comparing places and weak for exact local totals.

**What year is it?**
About 2016. The file is named `Emissions_Data_2023.csv` because that's the name the tutorial gave it, but the county populations add up to 318.6 million, which matches the mid-2010s, and NREL's published files are labeled 2016.

**So what can someone do with this?**
For a state, it shows which lever matters. A state like Missouri gains from both cleaner power and home efficiency. A state like Florida or Texas, with a mid-range grid but high use (air conditioning), gains more from efficiency. A state like New York is already low on both.

**Is the "top 10 states" chart misleading?**
It can be. On its own it suggests a concentration problem. Query 7 puts it next to population to show it isn't one.

## Data

- **Source:** NREL (National Renewable Energy Laboratory), *City and County Energy Profiles*, part of the SLOPE platform. [data.gov listing](https://catalog.data.gov/dataset/city-and-county-energy-profiles), DOI 10.25984/1788084.
- **License:** Creative Commons Attribution 4.0. Data by NREL, U.S. Department of Energy.
- **Size:** 3,142 rows (one per county), 58 columns, about 1.2 MB.
- **Columns used:** `state_abbr`, `county_state_name`, `latitude`, `longitude`, `population`, `GHG emissions mtons CO2e`. Numbers are stored as text with commas (for example `"156,670"`), so every query strips commas and casts to a number.

## How it works

1. Upload `data/Emissions_Data_2023.csv` to Databricks as the table `emissions_data`.
2. Run the queries in `sql_queries/` in the Databricks SQL editor.
3. Pin the results to a Databricks dashboard (exported in `dashboards/Emissions Dashboard.lvdash.json`).
4. Run `prep_tableau.py` to make `data/tableau_counties.csv` for the Tableau dashboard.

| Query | What it answers |
|---|---|
| `1. location_mapping.sql` | Latitude, longitude and emissions per county, for the map |
| `2. emissions_per_person.sql` | Highest emissions per person by county |
| `3. state_totals.sql` | Top 10 states by total emissions |
| `4. top_10_percentage.sql` | Share of national emissions from the top 10 states, using chained CTEs |
| `5. top_counties_by_emissions.sql` | Top 10 counties by total emissions |
| `6. state_emissions_per_person.sql` | Emissions per person for every state |
| `7. top_10_vs_population.sql` | Top 10 states' share of emissions compared with their share of population |

## Tableau dashboard

**[Open the interactive dashboard](https://public.tableau.com/views/USHomeElectricityEmissions/Emissionsdashboard)**

| View | Shows |
|---|---|
| Where the emissions are | Every county on a map: dot size is total emissions, color is emissions per person |
| Why some states emit more per person | Each state's home electricity use per person against its grid's emissions rate |
| Emissions per person by state | All 50 states and DC ranked |

Click a state in any view to highlight it in the others. State figures are computed as total emissions divided by total population (not an average of county figures).

The dashboard reads `data/tableau_counties.csv`, a clean version of the raw file made by `prep_tableau.py`. The script keeps only the home electricity columns, gives them clear names, removes the commas from numbers, and adds three columns calculated from the raw values: emissions per person, electricity per person, and grid emissions rate (emissions divided by electricity). It checks that all 3,142 counties are written and prints the national total (562.5 million tons) and the number of distinct grid rates (28) so the output can be compared with the findings above.

    python prep_tableau.py

## Databricks dashboard

![County emissions map](dashboards/Emissions%20per%20location.png)

| Panel | Shows |
|---|---|
| [Emissions per location](dashboards/Emissions%20per%20location.png) | Every county plotted on a US map |
| [Emissions vs Population](dashboards/Emissions%20vs%20Population.png) | County emissions per person against county population: the small rural counties sit at the high end |
| [Total Emissions by mTon CO2e](dashboards/Total%20Emissions%20by%20mTon%20CO2e.png) | Top 10 counties by total emissions |
| [Visualization](dashboards/visualization.png) | Top 10 states as a donut chart. Note: the slice percentages are shares of the top-10 total, not of the US (Texas shows 20.6% here but is 10.5% of the national total) |

## Verification

Every number in this README is recomputed from the CSV by `verify_claims.py`, which uses DuckDB so it runs on any laptop without Databricks:

```
pip install duckdb
python verify_claims.py
```

It prints PASS or FAIL for each of 20 claims. All 20 pass.

## Limits

- Home electricity only. It says nothing about industry, transport or total emissions.
- Modeled estimates from about 2016, not measurements, and not current.
- One year, so no trends over time.
- Each region's grid rate is applied evenly to every county in it, so two neighboring counties on the same grid differ only by electricity use.
- County per-person figures for very small counties are noisy.

## Skills used

Databricks SQL, CTEs and aggregation, per-capita normalization, data cleaning (text to numeric), geospatial mapping, Databricks dashboards, Tableau (calculated fields, maps, dashboard actions), checking results with DuckDB and Python.

This project started from a guided Databricks SQL tutorial. The queries, dashboard and analysis were built independently, and the findings above were checked against the data.
