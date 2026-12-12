from database.db import get_database
import bcrypt
from datetime import datetime
from bson.objectid import ObjectId

# --- HELPER FUNCTION ---
def parse_id(user_id):
    """Safely converts string IDs to MongoDB ObjectIds"""
    return ObjectId(user_id) if isinstance(user_id, str) else user_id

# --- AUTHENTICATION FUNCTIONS ---
def create_user(first_name, last_name, email, phone, password):
    db = get_database()
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    user_document = {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "password": hashed.decode('utf-8'),
        "total_correct": 0,
        "total_attempted": 0,
        "last_quiz_accuracy": None # NEW: Tracks the most recent quiz score
    }
    
    try:
        db.users.insert_one(user_document)
        return True
    except Exception:
        return False

def verify_user(email, password):
    db = get_database()
    user = db.users.find_one({"email": email})
    
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        user['id'] = str(user.pop('_id'))
        return user
    return None

def reset_password(email, phone, new_password):
    db = get_database()
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
    
    result = db.users.update_one(
        {"email": email, "phone": phone},
        {"$set": {"password": hashed.decode('utf-8')}}
    )
    return result.modified_count > 0

# --- TRACKING FUNCTIONS FOR DASHBOARD ---
def update_student_score(user_id, is_correct):
    db = get_database()
    inc_data = {"total_attempted": 1}
    if is_correct:
        inc_data["total_correct"] = 1
        
    db.users.update_one(
        {"_id": parse_id(user_id)},
        {"$inc": inc_data}
    )

# NEW FUNCTION: Saves the exact percentage of their latest quiz
def update_last_quiz_accuracy(user_id, correct, total):
    db = get_database()
    if total > 0:
        accuracy = (correct / total) * 100
        db.users.update_one(
            {"_id": parse_id(user_id)},
            {"$set": {"last_quiz_accuracy": round(accuracy, 1)}}
        )

def get_student_stats(user_id):
    db = get_database()
    # Updated to pull last_quiz_accuracy as well
    user = db.users.find_one({"_id": parse_id(user_id)}, {"total_correct": 1, "total_attempted": 1, "last_quiz_accuracy": 1})
    
    if user:
        return {
            'total_correct': user.get('total_correct', 0),
            'total_attempted': user.get('total_attempted', 0),
            'last_quiz_accuracy': user.get('last_quiz_accuracy', None) 
        }
    return {'total_correct': 0, 'total_attempted': 0, 'last_quiz_accuracy': None}

# --- DOCUMENT & CHAT FUNCTIONS ---
def get_user_documents(user_id):
    db = get_database()
    docs = db.user_documents.find({"user_id": str(user_id)}).sort("upload_date", -1)
    return [(doc['filename'], doc['upload_date']) for doc in docs]

def get_user_chat_history(user_id):
    db = get_database()
    chats = db.chat_history.find({"user_id": str(user_id)}).sort("timestamp", 1)
    return [(chat['role'], chat['content'], chat['timestamp']) for chat in chats]

def save_user_document(user_id, filename):
    db = get_database()
    db.user_documents.insert_one({
        "user_id": str(user_id), 
        "filename": filename, 
        "upload_date": datetime.now()
    })

def save_chat_message(user_id, role, content):
    db = get_database()
    db.chat_history.insert_one({
        "user_id": str(user_id), 
        "role": role, 
        "content": content, 
        "timestamp": datetime.now()
    })

def update_user_profile(email, new_first_name, new_last_name, new_phone):
    try:
        db = get_database()
        users_collection = db['users'] 
        
        result = users_collection.update_one(
            {"email": email},
            {"$set": {
                "first_name": new_first_name,
                "last_name": new_last_name,
                "phone": new_phone
            }}
        )
        return result.modified_count > 0 or result.matched_count > 0
    except Exception as e:
        print(f"CRITICAL ERROR in update_user_profile: {e}")
        return False
    
# --- DELETE ACCOUNT ---
def delete_user(email):
    try:
        db = get_database() 
        if db is not None:
            result = db.users.delete_one({"email": email})
            return result.deleted_count > 0 
        return False
    except Exception as e:
        print(f"Error deleting user from database: {e}")
        return False
