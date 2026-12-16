"""Recompute every number in the README from data/Emissions_Data_2023.csv.

Run from the repo root:  pip install duckdb  then  python verify_claims.py
Prints PASS or FAIL for each claim.
"""

import duckdb

CSV = "data/Emissions_Data_2023.csv"


def num(column: str) -> str:
    return f"TRY_CAST(REPLACE(\"{column}\", ',', '') AS DOUBLE)"


con = duckdb.connect()
# The CSV repeats some column names. DuckDB keeps the first "consumption (MWh)"
# (residential electricity) and renames later copies with a _1, _2 suffix.
con.execute(
    f"""
    CREATE TABLE county AS
    SELECT state_abbr AS st,
           county_state_name AS county,
           {num('population')} AS pop,
           {num('GHG emissions mtons CO2e')} AS ghg,
           {num('consumption (MWh)')} AS mwh
    FROM read_csv('{CSV}', header = true, all_varchar = true)
    """
)
con.execute("CREATE TABLE state AS SELECT st, SUM(ghg) ghg, SUM(pop) pop, SUM(mwh) mwh FROM county GROUP BY st")


def one(sql: str) -> object:
    return con.execute(sql).fetchone()[0]


def check(label: str, actual: object, expected: object) -> None:
    print(f"{'PASS' if actual == expected else 'FAIL'}  {label}: got {actual}, expected {expected}")


top10 = "(SELECT * FROM state ORDER BY ghg DESC LIMIT 10)"
check("county rows", one("SELECT COUNT(*) FROM county"), 3142)
check("states incl. DC", one("SELECT COUNT(*) FROM state"), 51)
check("national total, million tons", one("SELECT ROUND(SUM(ghg) / 1e6) FROM state"), 562)
check("total population, millions", one("SELECT ROUND(SUM(pop) / 1e6, 1) FROM state"), 318.6)
check(
    "distinct tons-per-MWh rates across all counties (one per power grid region)",
    one("SELECT COUNT(DISTINCT ROUND(ghg / mwh, 3)) FROM county"),
    28,
)
check("top 10 share of emissions %", one(f"SELECT ROUND(100 * SUM(ghg) / (SELECT SUM(ghg) FROM state), 1) FROM {top10}"), 50.9)
check("top 10 share of population %", one(f"SELECT ROUND(100 * SUM(pop) / (SELECT SUM(pop) FROM state), 1) FROM {top10}"), 48.8)
check("top state", one("SELECT st FROM state ORDER BY ghg DESC LIMIT 1"), "TX")
check("CA rank by emissions", one("SELECT r FROM (SELECT st, RANK() OVER (ORDER BY ghg DESC) r FROM state) WHERE st = 'CA'"), 7)
check("CA rank by population", one("SELECT r FROM (SELECT st, RANK() OVER (ORDER BY pop DESC) r FROM state) WHERE st = 'CA'"), 1)
check("national tons per person", one("SELECT ROUND(SUM(ghg) / SUM(pop), 2) FROM state"), 1.77)
check("highest per person", one("SELECT st || ' ' || ROUND(ghg / pop, 2) FROM state ORDER BY ghg / pop DESC LIMIT 1"), "MO 3.51")
check("lowest per person", one("SELECT st || ' ' || ROUND(ghg / pop, 2) FROM state ORDER BY ghg / pop LIMIT 1"), "NY 0.51")
check("MO electricity MWh per person", one("SELECT ROUND(mwh / pop, 1) FROM state WHERE st = 'MO'"), 4.9)
check("NY electricity MWh per person", one("SELECT ROUND(mwh / pop, 1) FROM state WHERE st = 'NY'"), 2.0)
check("MO tons per MWh", one("SELECT ROUND(ghg / mwh, 2) FROM state WHERE st = 'MO'"), 0.72)
check("NY tons per MWh", one("SELECT ROUND(ghg / mwh, 2) FROM state WHERE st = 'NY'"), 0.26)
check("top county", one("SELECT county FROM county ORDER BY ghg DESC LIMIT 1"), "Maricopa County, AZ")
check("LA County rank", one("SELECT r FROM (SELECT county, RANK() OVER (ORDER BY ghg DESC) r FROM county) WHERE county = 'Los Angeles County, CA'"), 6)
check(
    "largest county in per-person top 10 (population)",
    one("SELECT CAST(MAX(pop) AS INTEGER) FROM (SELECT * FROM county ORDER BY ghg / pop DESC LIMIT 10)"),
    42887,
)
