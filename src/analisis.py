"""Funciones de análisis y gráficos: COVID-19 en Chile y Latinoamérica (Our World in Data)."""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "data" / "owid_covid_latam.csv"
FIGURAS = RAIZ / "figures"

AZUL, NARANJA, GRIS, TINTA, TINTA2, GRILLA = "#257de0", "#f47230", "#b7b5ab", "#121117", "#4f4d58", "#ecebf0"
NOMBRES = {"Argentina": "Argentina", "Brazil": "Brasil", "Chile": "Chile", "Colombia": "Colombia",
           "Ecuador": "Ecuador", "Mexico": "México", "Peru": "Perú", "Uruguay": "Uruguay"}

# Períodos aproximados según la variante predominante en Chile
PERIODOS = {
    "Ola 1 (2020)": ("2020-03-01", "2020-12-31"),
    "Ola 2: Gamma/Lambda": ("2021-01-01", "2021-08-31"),
    "Delta": ("2021-09-01", "2021-12-31"),
    "Ómicron": ("2022-01-01", "2023-08-31"),
}
# OWID publica casos y muertes de Chile como totales semanales (fecha = domingo de cierre).
# En la semana que cierra el 27-mar-2022 Chile sumó de una vez ~11.000 muertes probables de
# meses anteriores. Se excluye esa semana para no inflar las tasas de Ómicron.
SEMANA_RECLASIFICACION = pd.Timestamp("2022-03-27")


def estilo() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "font.family": "DejaVu Sans", "font.size": 10, "text.color": TINTA,
        "axes.edgecolor": GRILLA, "axes.labelcolor": TINTA2, "axes.titlesize": 12,
        "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLA, "grid.linewidth": 0.8,
        "xtick.color": TINTA2, "ytick.color": TINTA2, "legend.frameon": False,
    })


def cargar() -> pd.DataFrame:
    df = pd.read_csv(DATOS, parse_dates=["date"])
    df["pais"] = df["location"].map(NOMBRES)
    return df


def chile(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["location"] == "Chile"].set_index("date").sort_index()


def tabla_periodos(cl: pd.DataFrame) -> pd.DataFrame:
    """Casos, ingresos a UCI y muertes por período, con tasas por 1.000 casos."""
    filas = []
    for nombre, (ini, fin) in PERIODOS.items():
        s = cl.loc[ini:fin]
        muertes = s["new_deaths"].drop(SEMANA_RECLASIFICACION, errors="ignore")
        # weekly_icu_admissions es una suma móvil de 7 días: se toma el último valor de cada semana
        uci = s["weekly_icu_admissions"].resample("W-SUN").last().sum()
        casos = s["new_cases"].sum()
        filas.append({
            "Período": nombre, "Desde": ini, "Hasta": fin,
            "Casos": int(casos), "Ingresos UCI": int(uci), "Muertes": int(muertes.sum()),
            "UCI por 1.000 casos": round(uci / casos * 1000, 1),
            "Muertes por 1.000 casos": round(muertes.sum() / casos * 1000, 1),
            "Pico de pacientes en UCI": int(s["icu_patients"].max()),
            "Fecha del pico": s["icu_patients"].idxmax().date(),
            "% con esquema completo al cierre": round(s["people_fully_vaccinated_per_hundred"].ffill().iloc[-1], 1)
            if s["people_fully_vaccinated_per_hundred"].notna().any() else 0.0,
        })
    return pd.DataFrame(filas)


def tabla_paises(df: pd.DataFrame, corte: str = "2022-12-31") -> pd.DataFrame:
    """Muertes COVID reportadas vs exceso de mortalidad acumulado (por millón) al último dato <= corte."""
    filas = []
    for loc, g in df.groupby("location"):
        g = g.sort_values("date")
        ex = g[["date", "excess_mortality_cumulative_per_million"]].dropna()
        ex = ex[ex["date"] <= corte]
        fecha = ex["date"].iloc[-1]
        pob = g["population"].iloc[0]
        reportadas = g.loc[g["date"] <= fecha, "new_deaths"].sum() / pob * 1e6
        vac = g[["date", "people_fully_vaccinated_per_hundred"]].dropna()
        d70 = vac.loc[vac["people_fully_vaccinated_per_hundred"] >= 70, "date"].min()
        filas.append({
            "País": NOMBRES[loc], "Fecha de corte": fecha.date(),
            "Muertes COVID reportadas por millón": round(reportadas),
            "Exceso de mortalidad por millón": round(ex["excess_mortality_cumulative_per_million"].iloc[-1]),
            "Exceso / reportadas": round(ex["excess_mortality_cumulative_per_million"].iloc[-1] / reportadas, 2),
            "Fecha 70% esquema completo": d70.date() if pd.notna(d70) else "No alcanzó",
        })
    return pd.DataFrame(filas).sort_values("Exceso de mortalidad por millón").reset_index(drop=True)


def _guardar(fig, nombre: str) -> Path:
    FIGURAS.mkdir(exist_ok=True)
    ruta = FIGURAS / nombre
    fig.savefig(ruta, facecolor="white")
    return ruta


def fig_olas(cl: pd.DataFrame) -> plt.Figure:
    s = cl.loc["2020-03-01":"2023-08-31"].copy()
    semanal = s.loc[s.index.dayofweek == 6, "new_deaths"].copy()
    semanal.loc[SEMANA_RECLASIFICACION] = np.nan
    muertes_7d = semanal / 7 / s["population"].iloc[0] * 1e6
    paneles = [
        (s["new_cases_smoothed_per_million"], "Casos nuevos por millón (prom. 7 días)"),
        (s["icu_patients"], "Pacientes COVID en UCI"),
        (muertes_7d, "Muertes por millón (promedio diario de cada semana)"),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    for ax, (serie, titulo) in zip(axes, paneles):
        ax.plot(serie.index, serie.values, color=AZUL, lw=2)
        ax.set_title(titulo, fontsize=10.5)
        for nombre, (ini, _) in list(PERIODOS.items())[1:]:
            ax.axvline(pd.Timestamp(ini), color=GRIS, lw=1, ls="--")
    for nombre, (ini, fin) in PERIODOS.items():
        mid = pd.Timestamp(ini) + (pd.Timestamp(fin) - pd.Timestamp(ini)) / 2
        axes[0].text(mid, axes[0].get_ylim()[1] * 0.92, nombre, ha="center", fontsize=8.5, color=TINTA2)
    pico = s["icu_patients"].idxmax()
    axes[1].annotate(f"Máximo: {int(s['icu_patients'].max()):,} pacientes\n({pico:%d-%m-%Y})".replace(",", "."),
                     xy=(pico, s["icu_patients"].max()), xytext=(70, -40), textcoords="offset points",
                     fontsize=8.5, color=TINTA2, arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.8))
    axes[2].annotate("Semana con ~11.000 muertes\nreclasificadas: excluida", xy=(SEMANA_RECLASIFICACION, 3.5),
                     xytext=(40, 30), textcoords="offset points", fontsize=8, color=TINTA2,
                     arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.8))
    axes[2].xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    axes[2].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.suptitle("Chile: tres indicadores de las olas de COVID-19 (2020-2023)", x=0.01, ha="left",
                 fontsize=13, fontweight="bold")
    fig.text(0.01, -0.01, "Fuente: Our World in Data. Líneas discontinuas: cambio de variante predominante (aprox.).",
             fontsize=8, color=TINTA2)
    fig.tight_layout()
    _guardar(fig, "01_olas_chile.png")
    return fig


def fig_uci_por_caso(tabla: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    y = tabla["UCI por 1.000 casos"]
    barras = ax.bar(tabla["Período"], y, color=AZUL, width=0.55, edgecolor="white", linewidth=2)
    for b, v, vac in zip(barras, y, tabla["% con esquema completo al cierre"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}".replace(".", ","), ha="center",
                fontweight="bold", fontsize=10)
        ax.text(b.get_x() + b.get_width() / 2, -4.2, f"Vacunación al cierre: {vac:.0f}%", ha="center",
                fontsize=8.5, color=TINTA2)
    ax.set_ylim(0, max(y) * 1.18)
    ax.set_ylabel("Ingresos a UCI por cada 1.000 casos")
    ax.grid(axis="x", visible=False)
    ax.set_title("Chile: ingresos a UCI por cada 1.000 casos confirmados, según período")
    fig.text(0.01, -0.06, "Fuente: Our World in Data. La razón también depende de cuántos casos se detectaron "
             "(testeo), no solo de la gravedad.", fontsize=8, color=TINTA2)
    fig.tight_layout()
    _guardar(fig, "02_uci_por_1000_casos.png")
    return fig


def fig_vacunacion(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(10, 5))
    d = df[(df["date"] >= "2021-01-01") & (df["date"] <= "2022-12-31")]
    etiquetas = []
    for loc, g in d.groupby("location"):
        s = g.set_index("date")["people_fully_vaccinated_per_hundred"].dropna()
        if s.empty:
            continue
        es_cl = loc == "Chile"
        ax.plot(s.index, s.values, color=AZUL if es_cl else GRIS, lw=2.6 if es_cl else 1.4, zorder=3 if es_cl else 2)
        etiquetas.append([s.values[-1], s.index[-1], loc, es_cl])
    # separa etiquetas que quedarían superpuestas (mínimo 3 puntos porcentuales)
    etiquetas.sort(key=lambda e: e[0])
    for i in range(1, len(etiquetas)):
        etiquetas[i][0] = max(etiquetas[i][0], etiquetas[i - 1][0] + 3)
    for y_, x_, loc, es_cl in etiquetas:
        ax.text(x_ + pd.Timedelta(days=6), y_, NOMBRES[loc], va="center", fontsize=8.5,
                color=TINTA if es_cl else TINTA2, fontweight="bold" if es_cl else "normal")
    ax.axhline(70, color=TINTA2, lw=0.8, ls=":")
    ax.text(pd.Timestamp("2021-01-10"), 71.5, "70% de la población", fontsize=8, color=TINTA2)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% de la población con esquema completo")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_title("Vacunación: Chile frente a otros siete países de Latinoamérica")
    fig.text(0.01, -0.02, "Fuente: Our World in Data. Las series terminan en el último dato reportado por cada país.",
             fontsize=8, color=TINTA2)
    fig.tight_layout()
    _guardar(fig, "03_vacunacion_latam.png")
    return fig


def fig_exceso(tabla: pd.DataFrame) -> plt.Figure:
    t = tabla.sort_values("Exceso de mortalidad por millón")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    yy = np.arange(len(t))
    rep, exc = t["Muertes COVID reportadas por millón"].values, t["Exceso de mortalidad por millón"].values
    ax.hlines(yy, np.minimum(rep, exc), np.maximum(rep, exc), color=GRIS, lw=2, zorder=1)
    ax.scatter(rep, yy, s=70, color=AZUL, zorder=3, edgecolor="white", linewidth=2, label="Muertes COVID reportadas")
    ax.scatter(exc, yy, s=70, color=NARANJA, marker="D", zorder=3, edgecolor="white", linewidth=2,
               label="Exceso de mortalidad estimado")
    ax.set_yticks(yy)
    ax.set_yticklabels([f"{p}" for p in t["País"]])
    for lab in ax.get_yticklabels():
        if lab.get_text() == "Chile":
            lab.set_fontweight("bold")
    for y_, r_ in zip(yy, t["Exceso / reportadas"]):
        ax.text(max(rep.max(), exc.max()) * 1.04, y_, f"{r_:.2f}".replace(".", ","), va="center", fontsize=8.5,
                color=TINTA2)
    ax.set_ylim(-0.6, len(t) + 0.2)
    ax.text(max(rep.max(), exc.max()) * 1.04, len(t) - 0.35, "exceso ÷\nreportadas", fontsize=8, color=TINTA2)
    ax.set_xlabel("Muertes por millón de habitantes, acumuladas hasta fines de 2022")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=9)
    ax.set_title("Muertes reportadas por COVID-19 vs exceso de mortalidad")
    fig.text(0.01, -0.04, "Fuente: Our World in Data (exceso: World Mortality Dataset y Human Mortality Database). Perú: corte octubre 2022.",
             fontsize=8, color=TINTA2)
    fig.tight_layout()
    _guardar(fig, "04_exceso_vs_reportadas.png")
    return fig
