import os
import anthropic

class ClaudeClient:
    def __init__(self):
        # 1. PASTE YOUR EXACT KEY INSIDE THE QUOTES BELOW
        raw_key = "add your own api here"
        
        # Automatically remove any accidental spaces or hidden newline characters
        self.api_key = raw_key.strip()
        
        # Initialize the Anthropic client
        self.client = anthropic.Anthropic(api_key=self.api_key)
        
        # Target model identifier
        self.model = "claude-sonnet-4-6" 

    def get_study_coach_response(self, history, current_prompt):
        """
        Safely formats chat histories and gets a response from Claude.
        Prevents 400 errors caused by blank or whitespace-only messages.
        """
        if not current_prompt or not current_prompt.strip():
            return "⚠️ System Warning: Your message is empty. Please type something before sending!"

        cleaned_messages = []
        for msg in history:
            if isinstance(msg, dict) and msg.get("content") and msg["content"].strip():
                role = msg.get("role", "user")
                cleaned_messages.append({
                    "role": role,
                    "content": msg["content"].strip()
                })

        cleaned_messages.append({
            "role": "user",
            "content": current_prompt.strip()
        })

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.7,
                system="You are an expert academic study coach. Guide the student clearly, encourage active recall, and break down complex concepts simply.",
                messages=cleaned_messages
            )
            return response.content[0].text

        except anthropic.BadRequestError as e:
            return f"❌ API Request Validation Error: {str(e)}"
        except Exception as e:
            return f"❌ An unexpected error occurred while reaching the AI engine: {str(e)}"
