# Renfe Delay Data Pipeline 🚆

How late are Spanish trains, and what goes along with those delays? This project scrapes live train data, crosses it with weather, track works and rolling stock, and answers five questions about it.

Individual project for *Programming for Data Science* (Data Science & AI degree, Universidad Politécnica de Madrid).

## Pipeline

```
Web scraping (Selenium) → Cleaning (pandas) → Master table → Analysis & charts (matplotlib)
```

| Source | Data |
|---|---|
| [horariotren.es](https://horariotren.es) | Running trains, service type, origin, destination, delay |
| [radardetrenes.com](https://radardetrenes.com) | Rolling stock specs and stops of each train |
| [aemet.es](https://www.aemet.es) (© AEMET) | Temperature, wind, rain and humidity by province |
| [adif.es](https://www.adif.es) | Active track works and incidents |

The result is a master table with one row per train and snapshot: **1,351 observations of 410 distinct trains** across 9 snapshots (the timestamped ones run from 27 Nov to 7 Dec 2026).

Some of the data wrangling involved:

- Parsing Spanish number formats (`2.200` kW is two thousand two hundred, `93,84` m is a decimal)
- Normalizing station names so that different websites can be joined
- A hand-made station → province table to link routes with weather and track works
- Splitting each works notice into one row per affected region

## Results

Overall mean delay is **12.9 min** (median 6), and about **50%** of observations are 5 minutes late or less.

### 1. Which services are the most delayed?

All trains in the sample are operated by Renfe, so the comparison is between service types. Among those with a large sample, AVE (high speed) has the highest mean delay (20.8 min) and Avant the lowest (6.0 min).

![Mean delay by service type](graficas/p1_retraso_medio_por_tipo.png)

![Delay distribution by service type](graficas/p1_distribucion_retraso_por_tipo.png)

### 2. Does rolling stock matter?

Only weakly. Correlations between delay and top speed, seats, power, length or mass are all below 0.16. Some manufacturer averages are driven by very few trains.

![Delay by rolling stock](graficas/p2_retraso_por_material.png)

### 3. Are trains near track works more delayed?

Yes, in this sample. Trains passing through a stretch under works average 14.9 min against 10.1 min for the rest (medians: 6 and 5). This is an association, not proof of cause: longer routes are also more likely to cross works.

![Delay and track works](graficas/p3_retraso_y_obras.png)

### 4. Does the weather matter?

No clear linear relationship: every correlation is below 0.07 in absolute value. There was very little rain during the captures.

![Weather vs delay](graficas/p4_clima_vs_retraso.png)

### 5. What time of day is worst?

The 17:00 snapshots show the highest mean delay, but only four different hours were captured, so no daily pattern can be claimed.

![Delay by hour](graficas/p5_retraso_por_hora.png)

## Getting started

Requires Python 3.10+.

```bash
git clone https://github.com/alvaromrtnnn/renfe-delay-data-pipeline.git
cd renfe-delay-data-pipeline
pip install -r requirements.txt
python main.py
```

This cleans the raw data, builds the master table, prints the summary tables and regenerates the charts.

To scrape a new snapshot first (requires Firefox):

```bash
python main.py --scraping
```

New snapshots are appended to the raw CSVs. The scrapers depend on each website's current layout, so they may break if a site changes.

## Project structure

```
├── main.py              # Entry point
├── scraping/            # Selenium scrapers
├── analisis/
│   ├── limpieza.py      # Data cleaning
│   ├── transformacion.py# Joins into the master table
│   └── preguntas.py     # Analysis and charts
├── datos/
│   ├── brutos/          # Raw scraped CSVs
│   ├── auxiliares/      # Station → province table
│   └── limpios/         # Cleaned data and master table
└── graficas/            # Generated charts
```

Code, comments and console output are in Spanish.

## Tech stack

Python · pandas · NumPy · matplotlib · Selenium
