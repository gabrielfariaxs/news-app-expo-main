from pathlib import Path
from pymongo import MongoClient
from temporalio import activity
import os
import pandas as pd

# Coloque suas credenciais do MongoDB Atlas aqui:
MONGODB_URI = "mongodb+srv://admin:admin123@cluster0.zxvwxxh.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGODB_DATABASE = "dataops_lab"
MONGODB_COLLECTION = "orders_raw"


@activity.defn
def generate_csv_activity() -> str:
    from app.generate_fake_csv import main as generate_csv_main

    generate_csv_main()
    return "data/raw/orders_fake_10mb.csv"


@activity.defn
def load_csv_to_mongodb_activity(csv_path: str) -> str:
    mongodb_uri = MONGODB_URI
    database_name = MONGODB_DATABASE
    collection_name = MONGODB_COLLECTION

    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(path)

    records = df.to_dict(orient="records")

    client = MongoClient(mongodb_uri)
    db = client[database_name]
    collection = db[collection_name]

    collection.delete_many({})
    if records:
        collection.insert_many(records)

    inserted_count = collection.count_documents({})
    client.close()

    return f"Inserted {inserted_count} documents into {database_name}.{collection_name}"


@activity.defn
def aggregate_orders_activity() -> list[dict]:
    mongodb_uri = MONGODB_URI
    database_name = MONGODB_DATABASE
    collection_name = MONGODB_COLLECTION

    client = MongoClient(mongodb_uri)
    db = client[database_name]
    collection = db[collection_name]

    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "total_orders": {"$sum": 1},
                "total_amount": {"$sum": "$amount"},
            }
        },
        {"$sort": {"total_amount": -1}},
    ]

    result = list(collection.aggregate(pipeline))
    client.close()

    normalized = []
    for item in result:
        normalized.append(
            {
                "status": item["_id"],
                "total_orders": item["total_orders"],
                "total_amount": round(float(item["total_amount"]), 2),
            }
        )

    return normalized
