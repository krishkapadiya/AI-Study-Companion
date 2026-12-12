import streamlit as st
from src.ai.claude_client import ClaudeClient
from database.chat import save_chat_session, get_user_chat_history

def render():
    # Grab the logged-in user's ID
    user_id = st.session_state.user_info['id']

    # 1. Header & Controls (Now with Save functionality!)
    col_text, col_save, col_clear = st.columns([2.5, 1, 1])
    with col_text:
        st.markdown("<h2 style='color: #F8FAFC; margin-bottom: 0;'>🤖 Personal AI Tutor</h2>", unsafe_allow_html=True)
        st.caption("Powered by Claude 3.5 Sonnet — High-retention learning strategies.")
        
    with col_save:
        st.write("") 
        if st.button("💾 Save Chat", width='stretch'):
            # Only save if the user has actually asked a question (more than just the greeting)
            if len(st.session_state.tutor_messages) > 1:
                # Automatically name the topic based on the user's first question!
                topic = st.session_state.tutor_messages[1]["content"][:35] + "..."
                save_chat_session(user_id, topic, st.session_state.tutor_messages)
                st.toast("Chat saved securely to your profile!", icon="✅")
            else:
                st.warning("Start a conversation first before saving!")

    with col_clear:
        st.write("") 
        if st.button("🧹 Clear Chat", width='stretch'):
            st.session_state.tutor_messages = [
                {"role": "assistant", "content": "Chat reset! What new topic are we diving into?"}
            ]
            st.rerun()

    st.markdown("---")

    # 2. History Dropdown Panel
    with st.expander("📚 View Past Conversations"):
        past_chats = get_user_chat_history(user_id)
        
        if not past_chats:
            st.info("No saved conversations yet. Click 'Save Chat' above to store a session!")
        else:
            for chat in past_chats:
                # Create a button for every past chat. If clicked, load the messages!
                chat_date = chat['created_at'].strftime('%b %d, %Y')
                if st.button(f"🗓️ {chat_date} - {chat['topic']}", key=str(chat['_id']), width='stretch'):
                    st.session_state.tutor_messages = chat['messages']
                    st.rerun()
                    
    st.write("") # Spacer

    # 3. Initialize Chat Memory
    if "tutor_messages" not in st.session_state:
        st.session_state.tutor_messages = [
            {"role": "assistant", "content": "Hello! I'm your AI Study Coach. What are we mastering together today? Feel free to paste definitions, ask for clarifications, or drop concepts you're stuck on!"}
        ]
        
    ai_client = ClaudeClient()
    
    # 4. Render Historical Messages
    for msg in st.session_state.tutor_messages:
        avatar_icon = "🤖" if msg["role"] == "assistant" else "👤"
        with st.chat_message(msg["role"], avatar=avatar_icon):
            st.markdown(msg["content"])
            
    # 5. Check for Pending AI Inference
    if st.session_state.tutor_messages[-1]["role"] == "user":
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Formulating learning breakdown..."):
                history_payload = st.session_state.tutor_messages[:-1]
                latest_query = st.session_state.tutor_messages[-1]["content"]
                
                response_text = ai_client.get_study_coach_response(history_payload, latest_query)
                st.markdown(response_text)
                
        st.session_state.tutor_messages.append({"role": "assistant", "content": response_text})
        st.rerun()
        
    # 6. Gemini-style Pinned Bottom Chat Input
    if user_input := st.chat_input("Ask a question (e.g., 'Explain backpropagation')..."):
        st.session_state.tutor_messages.append({"role": "user", "content": user_input})
        st.rerun()
