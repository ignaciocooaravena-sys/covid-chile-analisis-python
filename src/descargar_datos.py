"""Descarga el dataset COVID-19 de Our World in Data y guarda un subconjunto
liviano (Chile y países de comparación de Latinoamérica) en data/.

Uso:  python src/descargar_datos.py
"""
from pathlib import Path

import pandas as pd

URL = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv"
PAISES = ["Chile", "Argentina", "Brazil", "Colombia", "Ecuador", "Mexico", "Peru", "Uruguay"]
COLUMNAS = [
    "location", "date", "population",
    "new_cases", "new_deaths", "new_cases_smoothed_per_million", "new_deaths_smoothed_per_million",
    "icu_patients", "icu_patients_per_million", "weekly_icu_admissions",
    "people_fully_vaccinated_per_hundred", "total_boosters_per_hundred",
    "excess_mortality", "excess_mortality_cumulative_per_million",
    "stringency_index",
]
SALIDA = Path(__file__).resolve().parents[1] / "data" / "owid_covid_latam.csv"


def main() -> None:
    df = pd.read_csv(URL, usecols=COLUMNAS)
    df = df[df["location"].isin(PAISES)].sort_values(["location", "date"])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, index=False)
    print(f"{len(df):,} filas guardadas en {SALIDA}")


if __name__ == "__main__":
    main()
