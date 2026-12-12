from database.db import get_database
from datetime import datetime

def save_chat_session(user_id, topic_name, messages):
    """Saves a chat thread to the database."""
    db = get_database()
    
    # We create a new collection called 'ai_tutor_history'
    db.ai_tutor_history.insert_one({
        "user_id": user_id,
        "topic": topic_name,
        "messages": messages,
        "created_at": datetime.now()
    })
    return True

def get_user_chat_history(user_id):
    """Fetches all past chats for a specific user, newest first."""
    db = get_database()
    
    # .sort("created_at", -1) ensures the newest chats are at the top!
    history = list(db.ai_tutor_history.find({"user_id": user_id}).sort("created_at", -1))
    return history
