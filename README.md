# Sales Big Data Platform

Plateforme Big Data d'analyse des ventes et d'optimisation des stocks en temps réel.
Architecture ELT distribuée : Kafka/Flume → MongoDB → Spark → Redis → Power BI/Tableau/React.

## 📁 Structure du projet

- `ingestion/` : Configurations Kafka, Flume & API REST d'ingestion
- `bigdata/` : Jobs Apache Spark (PySpark / Scala)
  - `cleaning/` : sales_cleaner.py, inventory_cleaner.py
  - `processing/` : sales_analysis.py, stock_recommendations.py
- `data-generator/` : generate_data.py (10k à 1M lignes + injection d'anomalies)
- `datavis/` : Dashboards Power BI (.pbix), Tableau (.twbx) & App Web React
- `docs/` : Cahier des charges, architecture, contrats API & benchmarks
- `data/` : Dossier local pour les fichiers CSV générés (ignoré par Git)

## 🚀 Installation (Phase 2)

Prérequis : Docker, Docker Compose, Python 3.10+, 16 Go RAM.

```bash
docker compose up -d