import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, trim

def clean_sales_data():
    # Connexion au cluster Spark qui tourne dans Docker
    spark = SparkSession.builder \
        .appName("SalesCleaner") \
        .master("spark://spark-master:7077") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # Chemins des fichiers DANS DOCKER (on va monter un volume pour ça)
    input_path = "/app/data/sales.csv"
    clean_path = "/app/data/sales_clean"
    rejected_path = "/app/data/sales_rejected"

    print("📥 Lecture du fichier brut...")
    df = spark.read.csv(input_path, header=True, inferSchema=True)

    print(f"Nombre de lignes initial : {df.count()}")

    # Nettoyage basique
    df = df.withColumn("product_name", trim(col("product_name"))) \
           .withColumn("category", trim(col("category"))) \
           .withColumn("region", trim(col("region")))

    df = df.withColumn("date_parsed", to_date(col("date"), "yyyy-MM-dd"))

    # Règles de rejet
    is_rejected = (col("date_parsed").isNull()) | \
                  (col("quantity") <= 0) | \
                  (col("unit_price") <= 0)

    df_rejected = df.filter(is_rejected)
    df_clean = df.filter(~is_rejected).drop("date_parsed")

    print(f"✅ Lignes valides : {df_clean.count()}")
    print(f"❌ Lignes rejetées : {df_rejected.count()}")

    # Sauvegarde (le mode overwrite permet de relancer le script sans erreur)
    print("💾 Sauvegarde...")
    df_clean.write.mode("overwrite").parquet(clean_path)
    df_rejected.write.mode("overwrite").parquet(rejected_path)

    print("🎉 Nettoyage terminé avec succès !")
    spark.stop()

if __name__ == "__main__":
    clean_sales_data()