import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()  


def obter_banco():
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    banco = os.getenv("MONGO_DB", "aprendamais")

    cliente = MongoClient(uri)
    return cliente[banco]