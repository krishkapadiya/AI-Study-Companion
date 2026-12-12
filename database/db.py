import os
import certifi
import streamlit as st  # Added Streamlit import
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

# --- DATABASE CONFIGURATION ---
MONGO_URI = "mongodb+srv://krishkapadiya16_db_user:krish009@cluster0.srpkvjj.mongodb.net/?appName=Cluster0"
DB_NAME = "study_companion_db"

@st.cache_resource(show_spinner=False)  # 👈 Caches the database connection to reuse it!
def get_database():
    """Returns the MongoDB database instance."""
    # Combining certifi and custom timeout controls to keep it stable
    client = MongoClient(
        MONGO_URI, 
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000  # Stops it from freezing for 30 seconds
    )
    return client[DB_NAME]

@st.cache_resource(show_spinner=False)  # 👈 Prevents the terminal spam from happening on every click!
def init_db():
    """Initializes the database and ensures emails are unique without crashing the app."""
    try:
        db = get_database()
        # Force a network check right away
        db.client.admin.command('ping')
        db.users.create_index("email", unique=True)
        print("✅ MongoDB connected and initialized successfully!")
        return True
    except ServerSelectionTimeoutError:
        print("⚠️ DATABASE WARNING: Could not connect to MongoDB Atlas cluster.")
        print("👉 Please check your MongoDB Atlas Network Access (IP Whitelist) or change your network.")
        return False
    except Exception as e:
        print(f"⚠️ Unexpected Database Connection Error: {e}")
        return False
