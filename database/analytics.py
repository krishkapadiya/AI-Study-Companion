from database.db import get_database

def save_quiz_metric(user_id, filename, total, correct):
    """Saves a completed quiz summary into the MongoDB analytics collection."""
    db = get_database()
    db.quiz_analytics.insert_one({
        "user_id": user_id,
        "filename": filename,
        "total_questions": total,
        "correct_answers": correct
    })

def get_user_metrics(user_id):
    """Fetches combined analytics numbers from MongoDB."""
    db = get_database()
    
    # Use an aggregation pipeline to sum up the values
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {
            "_id": "$user_id",
            "quizzes_taken": {"$sum": 1},
            "total_q": {"$sum": "$total_questions"},
            "correct_q": {"$sum": "$correct_answers"}
        }}
    ]
    
    result = list(db.quiz_analytics.aggregate(pipeline))
    
    if result:
        data = result[0]
        return {
            "quizzes_taken": data["quizzes_taken"],
            "total_questions": data["total_q"],
            "correct_answers": data["correct_q"]
        }
    else:
        # Fallback to zeros if no data is found
        return {
            "quizzes_taken": 0,
            "total_questions": 0,
            "correct_answers": 0
        }
