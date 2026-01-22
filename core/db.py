import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

class MongoDB:
    def __init__(self):
        uri = os.getenv("MONGO_URI")
        if not uri:
            raise Exception("MONGO_URI not found")

        self.client = MongoClient(uri)
        # Use explicit database name
        self.db = self.client["accident_forensics"]
        self.cases = self.db["cases"]

    def save_case(self, case_data):
        case_data["created_at"] = datetime.utcnow()
        self.cases.insert_one(case_data)

    def get_all_cases(self):
        return list(self.cases.find({}, {"_id": 0}))
