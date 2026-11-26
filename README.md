# COVID-19 en Chile: olas, uso de UCI, vacunación y exceso de mortalidad

Análisis de datos abiertos en **Python** (pandas + matplotlib) sobre la pandemia de COVID-19 en Chile, comparado con siete países de Latinoamérica.

📓 **Análisis completo:** [`notebooks/analisis_covid_chile.ipynb`](notebooks/analisis_covid_chile.ipynb)

## Preguntas

1. ¿Cómo fueron las olas en Chile en casos, pacientes en UCI y muertes?
2. ¿Cuántos casos terminaron en UCI en cada período, y cómo cambió eso con la vacunación?
3. ¿Qué tan rápido vacunó Chile frente a la región?
4. ¿Cuánto se acercan las muertes COVID reportadas al exceso de mortalidad estimado?

## Hallazgos principales

| Período | Casos | Ingresos UCI por 1.000 casos | Muertes por 1.000 casos | Pico de pacientes en UCI |
|---|---:|---:|---:|---:|
| Ola 1 (2020) | 598.394 | 26,6 | 27,4 | 2.129 |
| Ola 2: Gamma/Lambda (ene-ago 2021) | 1.038.840 | 30,5 | 19,7 | **3.406** |
| Delta (sep-dic 2021) | 161.891 | 19,8 | 13,4 | 706 |
| Ómicron (2022-ago 2023) | 3.491.289 | **2,0** | 4,1 | 1.107 |

- **La mayor presión sobre las UCI fue la ola Gamma/Lambda** (3.406 pacientes el 27-04-2021), no la de Ómicron, aunque Ómicron tuvo más del triple de casos.
- **La razón UCI/casos cayó unas 15 veces** (de 30,5 a 2,0 por 1.000) entre la ola Gamma/Lambda y Ómicron, en paralelo con coberturas de vacunación sobre el 85%. La caída también refleja una variante menos grave, la inmunidad por infecciones previas y el testeo masivo.
- **Chile llegó al 70% con esquema completo el 02-09-2021**, de los primeros de la región junto a Uruguay.
- **Las muertes COVID reportadas en Chile coinciden con el exceso de mortalidad** (razón 0,96), mientras que en México y Ecuador el exceso fue más del doble de lo reportado. Comparar solo muertes reportadas castiga a los países que registran mejor.

![Olas en Chile](figures/01_olas_chile.png)
![UCI por 1.000 casos](figures/02_uci_por_1000_casos.png)
![Vacunación](figures/03_vacunacion_latam.png)
![Exceso de mortalidad](figures/04_exceso_vs_reportadas.png)

## Revisión de calidad de datos

- OWID publica los casos y muertes de Chile como **totales semanales** (fecha = domingo de cierre); las tasas se calculan por semana.
- La semana que cierra el **27-03-2022 trae 11.858 muertes**, la mayoría probables de meses anteriores reclasificadas de una vez. Se excluye de las tasas por período para no inflar la letalidad de Ómicron.

## Estructura

```
├── data/owid_covid_latam.csv      # subconjunto de OWID (Chile + 7 países)
├── notebooks/analisis_covid_chile.ipynb
├── src/
│   ├── descargar_datos.py         # descarga y filtra el dataset completo de OWID
│   └── analisis.py                # tablas y gráficos
├── figures/                       # gráficos generados
└── requirements.txt
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
python src/descargar_datos.py          # opcional: actualiza data/
jupyter nbconvert --to notebook --execute notebooks/analisis_covid_chile.ipynb
```

## Limitaciones

Son datos agregados por país, así que el análisis es descriptivo y no causal. Los períodos por variante son aproximados, y las razones por 1.000 casos dependen de cuánto se testeaba en cada momento. El exceso de mortalidad depende del modelo de muertes esperadas.

## Fuente y licencia

Datos: Mathieu, E. et al. (2020). *Coronavirus Pandemic (COVID-19)*. [Our World in Data](https://ourworldindata.org/coronavirus), licencia CC BY 4.0. El exceso de mortalidad proviene del World Mortality Dataset y de la Human Mortality Database, vía OWID.

Código: licencia MIT.

## Autor

**Ignacio Coo Aravena** — Enfermero, Red de Salud UC CHRISTUS · Datos en salud (Python, R, Power BI)
