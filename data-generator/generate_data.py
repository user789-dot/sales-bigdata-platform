import csv
import random
import string
import argparse
import json
from datetime import datetime, timedelta
import os

# --- CONSTANTES (Tirées du CONTRACTS.md) ---
PRODUITS = [
    {"product_id": "P001", "product_name": "Laptop",       "category": "Informatique", "price_range": (5000, 15000)},
    {"product_id": "P002", "product_name": "Souris",       "category": "Informatique", "price_range": (100, 400)},
    {"product_id": "P003", "product_name": "Clavier",      "category": "Informatique", "price_range": (150, 800)},
    {"product_id": "P004", "product_name": "Écran 24",     "category": "Informatique", "price_range": (1200, 3000)},
    {"product_id": "P005", "product_name": "Smartphone",   "category": "Téléphonie",  "price_range": (2000, 12000)},
    {"product_id": "P006", "product_name": "Tablette",     "category": "Téléphonie",  "price_range": (1500, 6000)},
    {"product_id": "P007", "product_name": "Casque",       "category": "Audio",       "price_range": (200, 1500)},
    {"product_id": "P008", "product_name": "Enceinte",     "category": "Audio",       "price_range": (300, 2000)},
    {"product_id": "P009", "product_name": "Imprimante",   "category": "Bureautique", "price_range": (800, 4000)},
    {"product_id": "P010", "product_name": "Scanner",      "category": "Bureautique", "price_range": (600, 2500)},
    {"product_id": "P011", "product_name": "Disque SSD",   "category": "Informatique","price_range": (400, 2000)},
    {"product_id": "P012", "product_name": "Câble HDMI",   "category": "Accessoires", "price_range": (30, 150)},
    {"product_id": "P013", "product_name": "Webcam",       "category": "Accessoires", "price_range": (150, 800)},
    {"product_id": "P014", "product_name": "Micro",        "category": "Audio",       "price_range": (100, 1200)},
    {"product_id": "P015", "product_name": "Routeur",      "category": "Réseau",      "price_range": (300, 1800)},
    {"product_id": "P016", "product_name": "Switch",       "category": "Réseau",      "price_range": (500, 3000)},
    {"product_id": "P017", "product_name": "Chargeur",     "category": "Accessoires", "price_range": (50, 300)},
    {"product_id": "P018", "product_name": "Batterie",     "category": "Accessoires", "price_range": (200, 900)},
    {"product_id": "P019", "product_name": "Sacoche",      "category": "Accessoires", "price_range": (100, 600)},
    {"product_id": "P020", "product_name": "Support",      "category": "Accessoires", "price_range": (80, 500)},
]
REGIONS = ["Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Agadir", "Oujda", "Meknès"]
ANOMALY_RATE = 0.05

def generate_sales_data(num_rows):
    print(f"Génération de {num_rows} lignes de ventes...")
    rows = []
    manifest = []
    
    # Date de départ (il y a 1 an)
    start_date = datetime.now() - timedelta(days=365)

    for i in range(1, num_rows + 1):
        sale_id = f"V{i:05d}"
        
        # 1. Choisir un produit au hasard
        prod = random.choice(PRODUITS)
        
        # 2. Générer des valeurs saines de base
        date_val = start_date + timedelta(days=random.randint(0, 365), hours=random.randint(0, 23))
        date_str = date_val.strftime("%Y-%m-%d")
        
        quantity = random.randint(1, 5)
        unit_price = round(random.uniform(prod["price_range"][0], prod["price_range"][1]), 2)
        region = random.choice(REGIONS)
        
        row = {
            "sale_id": sale_id,
            "date": date_str,
            "product_id": prod["product_id"],
            "product_name": prod["product_name"],
            "category": prod["category"],
            "quantity": quantity,
            "unit_price": unit_price,
            "region": region
        }

        # 3. INJECTION DES ANOMALIES (5% de chances)
        is_anomaly = random.random() < ANOMALY_RATE
        reason = ""

        if is_anomaly:
            anomaly_type = random.choice(["INVALID_DATE", "QUANTITY_NEGATIVE", "INVALID_PRICE", "DUPLICATE_SALE", "DIRTY_STRING"])
            
            if anomaly_type == "INVALID_DATE":
                row["date"] = "2026-13-45" # Date impossible
                reason = "INVALID_DATE"
            elif anomaly_type == "QUANTITY_NEGATIVE":
                row["quantity"] = -1
                reason = "QUANTITY_NEGATIVE"
            elif anomaly_type == "INVALID_PRICE":
                row["unit_price"] = 0.0
                reason = "INVALID_PRICE"
            elif anomaly_type == "DUPLICATE_SALE" and i > 1:
                row["sale_id"] = rows[-1]["sale_id"] # Duplique l'ID précédent
                reason = "DUPLICATE_SALE"
            elif anomaly_type == "DIRTY_STRING":
                row["product_name"] = f"  {prod['product_name']}  " # Espaces parasites
                row["region"] = region.lower() # Casse incohérente
                reason = "DIRTY_STRING"
            
            manifest.append({"line": i, "reason": reason, "sale_id": row["sale_id"]})

        rows.append(row)
    
    return rows, manifest

def generate_inventory_data():
    print("Génération du fichier de stock (inventory.csv)...")
    rows = []
    for prod in PRODUITS:
        rows.append({
            "product_id": prod["product_id"],
            "product_name": prod["product_name"],
            "current_stock": random.randint(0, 500),
            "lead_time": random.randint(1, 15),
            "safety_stock": random.randint(5, 50)
        })
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10000, help="Nombre de lignes de ventes à générer")
    parser.add_argument("--out-dir", type=str, default="../data", help="Dossier de sortie des fichiers CSV")
    args = parser.parse_args()

    # S'assurer que le dossier data existe
    if not os.path.exists(args.out_dir):
        os.makedirs(args.out_dir)

    # Générer les Ventes
    sales_rows, manifest = generate_sales_data(args.rows)
    sales_file = os.path.join(args.out_dir, "sales.csv")
    with open(sales_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["sale_id", "date", "product_id", "product_name", "category", "quantity", "unit_price", "region"])
        writer.writeheader()
        writer.writerows(sales_rows)
    print(f"✅ Fichier créé : {sales_file}")

    # Sauvegarder le manifeste des anomalies
    manifest_file = os.path.join(args.out_dir, "anomalies_manifest.json")
    with open(manifest_file, mode='w', encoding='utf-8') as f:
        json.dump({"generated_at": datetime.now().isoformat(), "total_rows": args.rows, "anomalies": manifest}, f, indent=4)
    print(f"✅ Manifeste créé : {manifest_file}")

    # Générer les Stocks
    inv_rows = generate_inventory_data()
    inv_file = os.path.join(args.out_dir, "inventory.csv")
    with open(inv_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "product_name", "current_stock", "lead_time", "safety_stock"])
        writer.writeheader()
        writer.writerows(inv_rows)
    print(f"✅ Fichier créé : {inv_file}")

    print("\n🎉 Génération terminée avec succès !")

if __name__ == "__main__":
    main()