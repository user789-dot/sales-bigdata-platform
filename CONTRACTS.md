# CONTRACTS.md — Contrats d'interface v1.0

**Projet :** Plateforme Big Data d'analyse des ventes et d'optimisation des stocks en temps réel
**Version :** 1.0 — Décembre 2026
**Équipe :** M1 , M2 , M3 
**Statut :** À valider par les 3 membres avant Phase 2

---

## 1. Schémas des sources d'entrée

### 1.1. Flux Ventes (`sales.csv` / topic `sales-events`)

| Champ | Type | Exemple | Contrainte |
|---|---|---|---|
| sale_id | String | V001 | Unique, requis |
| date | String ISO 8601 | 2026-01-01 | Format YYYY-MM-DD ou YYYY-MM-DDTHH:mm:ss |
| product_id | String | P001 | Requis, clé de jointure |
| product_name | String | Laptop | Trim + casse standardisée |
| category | String | Informatique | Trim |
| quantity | Integer | 2 | Strictement > 0 |
| unit_price | Decimal | 7500.00 | Strictement > 0 |
| region | String | Casablanca | Trim |

**Exemple CSV :**
sale_id,date,product_id,product_name,category,quantity,unit_price,region
V001,2026-01-01,P001,Laptop,Informatique,2,7500.00,Casablanca

**Contrat JSON (API ) :**
{
  "sale_id": "string",
  "date": "string ISO 8601",
  "product_id": "string",
  "product_name": "string",
  "category": "string",
  "quantity": "integer > 0",
  "unit_price": "decimal > 0",
  "region": "string"
}

### 1.2. Flux Stocks (`inventory.csv` / topic `inventory-events`)

| Champ | Type | Exemple | Contrainte |
|---|---|---|---|
| product_id | String | P001 | Requis, clé de jointure |
| product_name | String | Laptop | — |
| current_stock | Integer | 20 | >= 0 |
| lead_time | Integer | 5 | > 0 (jours) |
| safety_stock | Integer | 10 | >= 0 |

**Exemple CSV :**
product_id,product_name,current_stock,lead_time,safety_stock
P001,Laptop,20,5,10

**Contrat JSON :**
{
  "product_id": "string",
  "product_name": "string",
  "current_stock": "integer >= 0",
  "lead_time": "integer > 0",
  "safety_stock": "integer >= 0"
}

---

## 2. Topics Kafka

| Topic | Producteur | Consommateur | Partitions | Rétention | Clé de message |
|---|---|---|---|---|---|
| sales-events | API REST / Flume | Spark Streaming | 3 | 7 jours | sale_id |
| inventory-events | API REST / Flume | Spark Streaming | 3 | 7 jours | product_id |

Convention de nommage : kebab-case avec suffixe -events.

---

## 3. Collections MongoDB (7 collections)

Toutes les collections portent import_id ou batch_id. Encodage UTF-8, snake_case.

### 3.1. `imports` (Zone Contrôle)
{
  "_id": "ObjectId",
  "import_id": "IMP-2026-001",
  "source": "csv | api",
  "type": "sales | inventory",
  "file_name": "sales.csv",
  "row_count": 10000,
  "status": "PENDING | READY_FOR_PROCESSING | PROCESSING | COMPLETED | FAILED",
  "created_at": "ISODate",
  "updated_at": "ISODate",
  "error_message": null
}

### 3.2. `sales_raw` (Zone Raw)
{
  "_id": "ObjectId",
  "import_id": "IMP-2026-001",
  "sale_id": "V001",
  "date": "2026-01-01",
  "product_id": "P001",
  "product_name": "Laptop",
  "category": "Informatique",
  "quantity": 2,
  "unit_price": 7500.00,
  "region": "Casablanca",
  "ingested_at": "ISODate",
  "raw_payload": { "...": "copie exacte de l'événement d'origine" }
}

### 3.3. `inventory_raw` (Zone Raw)
{
  "_id": "ObjectId",
  "import_id": "IMP-2026-001",
  "product_id": "P001",
  "product_name": "Laptop",
  "current_stock": 20,
  "lead_time": 5,
  "safety_stock": 10,
  "ingested_at": "ISODate",
  "raw_payload": { "...": "..." }
}

### 3.4. `sales_clean` (Zone Clean)
Identique à sales_raw + champs de normalisation :
{
  "...": "...",
  "product_name": "Laptop",
  "category": "Informatique",
  "region": "Casablanca",
  "cleaned_at": "ISODate",
  "batch_id": "BATCH-2026-001"
}

### 3.5. `sales_rejected` (Zone Quarantaine)
{
  "_id": "ObjectId",
  "import_id": "IMP-2026-001",
  "raw_document": { "...": "document brut rejeté" },
  "rejection_reason": "INVALID_DATE | QUANTITY_NEGATIVE | INVALID_PRICE | DUPLICATE_SALE",
  "rejected_at": "ISODate"
}

### 3.6. `sales_analytics` (Zone Analytics)
{
  "_id": "ObjectId",
  "batch_id": "BATCH-2026-001",
  "period_type": "global | daily | monthly | category | region | top10",
  "period_value": "2026-01-01",
  "total_revenue": 150000.00,
  "total_quantity": 20,
  "transaction_count": 10,
  "top_products": [ { "product_id": "P001", "revenue": 75000 } ],
  "computed_at": "ISODate"
}

### 3.7. `inventory_analytics` (Zone Analytics)
{
  "_id": "ObjectId",
  "batch_id": "BATCH-2026-001",
  "product_id": "P001",
  "product_name": "Laptop",
  "current_stock": 20,
  "avg_daily_demand": 4.0,
  "lead_time": 5,
  "safety_stock": 10,
  "coverage_days": 5.0,
  "reorder_threshold": 30.0,
  "reorder_recommended": true,
  "alert_priority": "CRITICAL | WARNING | OK",
  "computed_at": "ISODate"
}

---

## 4. Clés Redis

| Clé | Type | Contenu | TTL |
|---|---|---|---|
| dashboard:global | Hash | total_revenue, total_quantity, transaction_count, active_alerts | 60 s |
| sales:top:revenue | Sorted Set | 10 produits (score = CA) | 60 s |
| sales:top:quantity | Sorted Set | 20 produits (score = volume) | 60 s |
| sales:regions | Hash | CA par région | 60 s |
| inventory:alerts | Sorted Set | Produits en alerte (score = déficit = threshold - current_stock) | 30 s |

Convention : snake_case avec préfixe dashboard:, sales:, inventory:.

---

## 5. Machine à états `imports`

PENDING → READY_FOR_PROCESSING → PROCESSING → COMPLETED
                                          └→ FAILED

Règles :
- Aucune transition arrière.
- Interdiction d'exécution simultanée sur le même import_id (verrou MongoDB via findOneAndUpdate).
- FAILED enregistre error_message.

---

## 6. Formules métier + cas de test

| # | Formule | Cas de test | Résultat attendu |
|---|---|---|---|
| 1 | CA = Σ(quantity × unit_price) | V001: 2×7500, V002: 1×2000 | 17000 |
| 2 | Demande moy. = Qté totale / Nb jours | 40 unités sur 10 jours | 4.0/jour |
| 3 | Couverture = stock / demande moy. | 20 / 4 | 5.0 jours |
| 4 | Seuil = (demande × lead_time) + safety | (4×5) + 10 | 30 |
| 5 | Alerte si stock < seuil (strict) | 20 < 30 | reorder_recommended = true |

Cas limites :
- Demande = 0 → couverture = ∞ (Infinity ou null en JSON)
- Produit sans vente → demande = 0, pas de division par zéro
- Stock = seuil → pas d'alerte (< strict)

---

## 7. Contrats API REST

### POST /api/import/sales
- Body : multipart/form-data (fichier CSV)
- Réponse 202 : { "import_id": "IMP-2026-001", "status": "PENDING" }

### POST /api/import/inventory
- Idem.

### GET /api/dashboard/global
- Réponse 200 : { "total_revenue": ..., "total_quantity": ..., "transaction_count": ..., "active_alerts": ... } ← lu depuis Redis

### GET /api/stocks/alerts
- Réponse 200 : [ { "product_id": "P001", "deficit": 10, "priority": "CRITICAL" } ] ← lu depuis Redis

---

## 8. Index MongoDB

| Collection | Index | Type |
|---|---|---|
| sales_raw | { import_id: 1, sale_id: 1 } | composé |
| sales_clean | { sale_id: 1 } | unique |
| sales_rejected | { import_id: 1, rejection_reason: 1 } | composé |
| inventory_analytics | { product_id: 1, reorder_recommended: 1 } | composé |

---

## 9. Conventions
- Encodage : UTF-8
- Nommage : snake_case
- Dates : ISO 8601 (YYYY-MM-DD ou YYYY-MM-DDTHH:mm:ss)
- Décimales : point (.), 2 décimales
- Devise : MAD (non stockée, implicite)
- Fuseau horaire : UTC

---

## 10. Règles de rejet (mapping motif → condition)

| Motif | Condition |
|---|---|
| INVALID_DATE | Date manquante, malformée ou hors plage |
| QUANTITY_NEGATIVE | quantity manquante, <= 0, ou non numérique |
| INVALID_PRICE | unit_price manquant, <= 0, ou non numérique |
| DUPLICATE_SALE | sale_id déjà présent (conserver la 1ère occurrence) |

Nettoyage automatique (pas de rejet) : trim sur product_name, category, region ; standardisation de la casse.

---

## 11. Données de référence (générateur)

### 11.1. Produits (20 produits)

| product_id | product_name | category | prix min | prix max |
|---|---|---|---|---|
| P001 | Laptop | Informatique | 5000 | 15000 |
| P002 | Souris | Informatique | 100 | 400 |
| P003 | Clavier | Informatique | 150 | 800 |
| P004 | Écran 24" | Informatique | 1200 | 3000 |
| P005 | Smartphone | Téléphonie | 2000 | 12000 |
| P006 | Tablette | Téléphonie | 1500 | 6000 |
| P007 | Casque | Audio | 200 | 1500 |
| P008 | Enceinte | Audio | 300 | 2000 |
| P009 | Imprimante | Bureautique | 800 | 4000 |
| P010 | Scanner | Bureautique | 600 | 2500 |
| P011 | Disque SSD | Informatique | 400 | 2000 |
| P012 | Câble HDMI | Accessoires | 30 | 150 |
| P013 | Webcam | Accessoires | 150 | 800 |
| P014 | Micro | Audio | 100 | 1200 |
| P015 | Routeur | Réseau | 300 | 1800 |
| P016 | Switch | Réseau | 500 | 3000 |
| P017 | Chargeur | Accessoires | 50 | 300 |
| P018 | Batterie | Accessoires | 200 | 900 |
| P019 | Sacoche | Accessoires | 100 | 600 |
| P020 | Support | Accessoires | 80 | 500 |

### 11.2. Régions (8)
Casablanca, Rabat, Marrakech, Fès, Tanger, Agadir, Oujda, Meknès

### 11.3. Paramètres stocks
- lead_time : 1–15 jours
- safety_stock : 5–50 unités
- current_stock : 0–500 unités

### 11.4. Taux d'anomalies cible : 5 %

| Motif | Taux |
|---|---|
| INVALID_DATE | 1 % |
| QUANTITY_NEGATIVE | 1 % |
| INVALID_PRICE | 1 % |
| DUPLICATE_SALE | 1 % |
| DIRTY_STRING | 1 % |

---

## 12. Manifeste d'anomalies

Le générateur produit anomalies_manifest.json :
{
  "generated_at": "ISODate",
  "total_rows": 10000,
  "anomaly_rate": 0.05,
  "anomalies": [
    { "line": 42, "reason": "INVALID_DATE", "sale_id": "V0042" }
  ]
}
Sert à comparer ce que Spark a rejeté avec ce qui a été injecté (Expérience 2).

---

## 13. Cohérence sales ↔ inventory
Chaque product_id de inventory.csv doit exister dans sales.csv. Le générateur génère d'abord le référentiel produits, puis sales.csv, puis inventory.csv à partir du même référentiel.

---

## 14. Validation

| Membre | Rôle | Date de validation | Signature |
|---|---|---|---|
| M1 |  | | |
| M2 |  | | |
| M3 | | | |