import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim

def clean_inventory_data():
    spark = SparkSession.builder \
        .appName("InventoryCleaner") \
        .master("spark://spark-master:7077") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    input_path = "/app/data/inventory.csv"
    clean_path = "/app/data/inventory_clean"

    print("📥 Lecture du fichier brut...")
    df = spark.read.csv(input_path, header=True, inferSchema=True)

    print(f"Nombre de lignes initial : {df.count()}")

    # Nettoyage des chaînes
    df_clean = df.withColumn("product_name", trim(col("product_name")))

    # Règles de rejet (stock < 0, lead_time <= 0)
    # Comme on n'a pas généré d'anomalies dans inventory pour l'instant, 
    # tout passera, mais c'est la bonne pratique.
    df_clean = df_clean.filter((col("current_stock") >= 0) & (col("lead_time") > 0))

    print(f"✅ Lignes valides : {df_clean.count()}")

    print("💾 Sauvegarde...")
    df_clean.write.mode("overwrite").parquet(clean_path)

    print("🎉 Nettoyage terminé avec succès !")
    spark.stop()

if __name__ == "__main__":
    clean_inventory_data()