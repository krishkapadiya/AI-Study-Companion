import json
import random
import re
from src.ai.claude_client import ClaudeClient

def generate_quiz_from_chunks(document_chunks, filename, num_questions=3, difficulty="Medium"):
    if not document_chunks:
        return []
        
    # Pick a rotating slice of chunks to keep the content fresh
    sampled_chunks = random.sample(document_chunks, min(len(document_chunks), 5))
    sample_context = "\n---\n".join(sampled_chunks)
    
    # 🚨 UPDATED PROMPT: Forcing brief explanations to prevent token cut-off on 10-question exams
    prompt = (
        f"You are a strict data API. Create exactly {num_questions} multiple-choice questions "
        f"based ONLY on this text from {filename}.\n\n"
        f"Difficulty: {difficulty}\n"
        f"- Easy: Basic recall.\n"
        f"- Medium: Application.\n"
        f"- Hard: Deep analysis.\n\n"
        f"CRITICAL RULES:\n"
        f"1. Output ONLY a valid JSON array. No conversational text.\n"
        f"2. Keep the 'explanation' very brief (1 sentence max) so your output does not get cut off.\n"
        f"3. Do not wrap the JSON in markdown blocks (```json).\n\n"
        f"Structure exactly like this:\n"
        f"[\n"
        f"  {{\n"
        f"    \"question\": \"Question text here?\",\n"
        f"    \"options\": [\"A\", \"B\", \"C\", \"D\"],\n"
        f"    \"correct_index\": 0,\n"
        f"    \"explanation\": \"Very brief explanation.\"\n"
        f"  }}\n"
        f"]\n\n"
        f"Source Material:\n{sample_context}"
    )
    
    ai_agent = ClaudeClient()
    response = ai_agent.get_study_coach_response([], prompt)
    
    # --- AGGRESSIVE CLEANING ---
    # Sometimes Claude ignores instructions and adds ```json anyway. This strips it out.
    clean_text = response.replace("```json", "").replace("```", "").strip()
    
    try:
        # Extract the JSON array
        match = re.search(r'\[.*\]', clean_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(clean_text)
    except Exception as e:
        # If it fails, print a massive error in the terminal so we can see the cutoff
        print("\n================ AI PARSING ERROR ================")
        print(f"Error Type: {str(e)}")
        print(f"Raw AI Output that broke the system:\n{clean_text}")
        print("==================================================\n")
        return []

def diagnose_weaknesses(wrong_questions_data):
    if not wrong_questions_data:
        return None
        
    prompt = (
        f"A student got these questions wrong:\n{json.dumps(wrong_questions_data, indent=2)}\n\n"
        f"Respond EXACTLY with a valid JSON object containing 'weak_topics' (array of strings) "
        f"and 'review_recommendations' (array of strings).\n"
        f"No markdown blocks, no introductory text."
    )
    
    ai_agent = ClaudeClient()
    response = ai_agent.get_study_coach_response([], prompt)
    
    clean_text = response.replace("```json", "").replace("```", "").strip()
    
    try:
        match = re.search(r'\{.*\}', clean_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(clean_text)
    except Exception as e:
        print(f"Diagnosis Parsing Error: {str(e)}")
        return None
