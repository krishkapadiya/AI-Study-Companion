from src.ai.claude_client import ClaudeClient

def generate_study_plan(document_context, goal, days_available):
    """
    Analyzes the document context and generates a structured study plan.
    """
    prompt = (
        f"You are a master academic coach. Create a {days_available}-day study plan "
        f"to help the student achieve the following goal: {goal}.\n\n"
        f"Use the following course material content to guide your plan:\n"
        f"{document_context[:2000]}\n\n" # Use a slice to stay within token limits
        f"Output the plan as a clear, day-by-day breakdown including "
        f"what topics to read and what active recall exercises to perform."
    )
    
    ai_agent = ClaudeClient()
    return ai_agent.get_study_coach_response([], prompt)
