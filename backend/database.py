from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
import os

class Database:
    def __init__(self):
        # Default MongoDB URI
        self.uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.client = None
        self.db = None
        self.collection = None
        self.connect()

    def connect(self):
        try:
            # Short timeout for quick failure if MongoDB is not running
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=2000)
            # Trigger a ping to verify connection
            self.client.admin.command('ping')
            self.db = self.client["fake_news_db"]
            self.collection = self.db["history"]
            print("Successfully connected to MongoDB.")
        except ConnectionFailure:
            print("Failed to connect to MongoDB. History will not be saved.")
            self.client = None

    def insert_prediction(self, text: str, prediction: str, confidence: float):
        if self.client and self.collection is not None:
            doc = {
                "text": text,
                "prediction": prediction,
                "confidence": confidence,
                "timestamp": datetime.utcnow()
            }
            try:
                self.collection.insert_one(doc)
            except Exception as e:
                print(f"Error inserting into MongoDB: {e}")
                
    def get_history(self, limit=10):
        if self.client and self.collection is not None:
            try:
                # Sort by timestamp descending
                cursor = self.collection.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
                history = list(cursor)
                # Convert datetime to string for JSON serialization
                for item in history:
                    if "timestamp" in item:
                        item["timestamp"] = item["timestamp"].isoformat()
                return history
            except Exception as e:
                print(f"Error fetching history: {e}")
                return []
        return []

db = Database()
