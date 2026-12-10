import os
from pyspark.sql import SparkSession
from pymongo import MongoClient
import json

def insert_to_mongo():
    # 1. Connexion au cluster Spark Docker
    spark = SparkSession.builder \
        .appName("MongoInserter") \
        .master("spark://spark-master:7077") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # 2. Connexion à MongoDB (le port 27017 est exposé sur ton Windows)
    print("🔌 Connexion à MongoDB...")
    client = MongoClient("mongodb://admin:admin123@mongodb:27017/")
    db = client["sales_db"]

    # 3. Lecture des données propres (Parquet)
    print("📥 Lecture des données propres...")
    df_clean = spark.read.parquet("/app/data/sales_clean")
    
    # 4. Conversion en JSON
    print("🔄 Conversion au format JSON...")
    rows = df_clean.limit(1000).toJSON().collect() 
    
    # 5. Insertion dans MongoDB
    collection = db["sales_clean"]
    print(f"💾 Insertion de {len(rows)} documents dans MongoDB...")
    
    # On vide la collection avant d'insérer (idempotence)
    collection.delete_many({}) 
    
    documents = [json.loads(row) for row in rows]
    collection.insert_many(documents)

    print(f"🎉 {len(documents)} documents insérés dans la collection 'sales_clean' !")
    print(f"📊 Total dans la base : {collection.count_documents({})} documents")
    
    spark.stop()
    client.close()

if __name__ == "__main__":
    insert_to_mongo()