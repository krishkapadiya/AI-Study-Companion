import streamlit as st
import os
from src.utils.pdf_reader import extract_text_from_pdf
from src.utils.text_chunker import split_text_into_chunks
from src.ai.rag_engine import get_relevant_context
from src.ai.claude_client import ClaudeClient

def render():
    # 1. Page Header Block
    col_text, col_btn = st.columns([4, 1])
    with col_text:
        st.markdown("<h2 style='color: #F8FAFC; margin-bottom: 0;'>📄 Document Q&A</h2>", unsafe_allow_html=True)
        st.caption("Upload chapters or research papers to query them instantly.")
        
    with col_btn:
        st.write("") # Spacer to align button
        if st.session_state.get("uploaded_filename"):
            if st.button("🗑️ Clear Document", width='stretch'):
                st.session_state.active_chunks = None
                st.session_state.uploaded_filename = None
                st.session_state.pdf_qa_history = []
                st.session_state.pending_pdf_query = None # Clear pending state too
                st.rerun()

    st.markdown("---")

    # Setup Upload Directory
    UPLOAD_DIR = os.path.join("uploads", "pdfs")
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Initialize State robustly
    if "active_chunks" not in st.session_state:
        st.session_state.active_chunks = None
    if "uploaded_filename" not in st.session_state:
        st.session_state.uploaded_filename = None
    if "pdf_qa_history" not in st.session_state:
        st.session_state.pdf_qa_history = []
    if "pending_pdf_query" not in st.session_state:
        st.session_state.pending_pdf_query = None

    # ==========================================
    # --- DYNAMIC LAYOUT SWITCHER ---
    # ==========================================

    # STATE 1: NO DOCUMENT UPLOADED
    if not st.session_state.uploaded_filename:
        with st.container(border=True):
            st.markdown("<div style='text-align: center; padding: 2rem 1rem;'>", unsafe_allow_html=True)
            st.markdown("<span style='font-size: 3rem;'>📥</span>", unsafe_allow_html=True)
            st.markdown("<h4 style='color: #F8FAFC; margin-top:10px;'>Upload Document to Begin</h4>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
            uploaded_file = st.file_uploader("Upload PDF material", type=["pdf"], label_visibility="collapsed")
            
            if uploaded_file:
                with st.spinner("Analyzing document structure..."):
                    saved_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
                    with open(saved_path, "wb") as f:
                        f.write(uploaded_file.getvalue())
                    
                    raw_text = extract_text_from_pdf(saved_path)
                    chunks = split_text_into_chunks(raw_text)
                    
                    st.session_state.active_chunks = chunks
                    st.session_state.uploaded_filename = uploaded_file.name
                    st.session_state.pdf_qa_history = []
                    st.session_state.pending_pdf_query = None
                    st.rerun()

    # STATE 2: DOCUMENT UPLOADED (Full-Width Chat)
    else:
        # Compact Status Banner at the top
        st.info(f"📂 **Active Document:** {st.session_state.uploaded_filename} &nbsp; | &nbsp; 🧩 **{len(st.session_state.active_chunks)} Study Segments Loaded**")
        st.write("") # Spacer before chat

        # 1. Render Historical Chat Thread normally
        for q, a in st.session_state.pdf_qa_history:
            with st.chat_message("user", avatar="👤"):
                st.markdown(q)
            with st.chat_message("assistant", avatar="📄"):
                if "I cannot find this topic" in a:
                    st.warning(a)
                else:
                    st.markdown(a)
                    
        # 2. Check for Pending Query (Executes BEFORE the search bar is drawn)
        if st.session_state.pending_pdf_query:
            user_query = st.session_state.pending_pdf_query
            
            with st.chat_message("user", avatar="👤"):
                st.markdown(user_query)
                
            with st.chat_message("assistant", avatar="📄"):
                with st.spinner("Searching document layers..."):
                    context_data = get_relevant_context(user_query, st.session_state.active_chunks)
                    
                    if not context_data.strip():
                        ai_response = "⚠️ I cannot find this topic in your document."
                        st.warning(ai_response)
                    else:
                        augmented_prompt = (
                            f"CRITICAL INSTRUCTION: You are an absolute closed-book QA assistant. "
                            f"You must answer the student's question using ONLY the source text excerpt provided below. "
                            f"If the answer cannot be completely derived from the text below, or if the user is asking "
                            f"about an outside topic, you MUST respond exactly with: 'I cannot find this topic in your document.'\n"
                            f"Do NOT use your pre-trained general knowledge to answer.\n\n"
                            f"Active Document Name: {st.session_state.uploaded_filename}\n"
                            f"--- START SOURCE EXCERPT DATA ---\n"
                            f"{context_data}\n"
                            f"--- END SOURCE EXCERPT DATA ---\n\n"
                            f"Student Question: {user_query}\n"
                            f"Strict Answer:"
                        )
                        
                        ai_agent = ClaudeClient()
                        ai_response = ai_agent.get_study_coach_response([], augmented_prompt)
                        st.markdown(ai_response)
                        
            # Save the final AI response to history and lock it in
            st.session_state.pdf_qa_history.append((user_query, ai_response))
            st.session_state.pending_pdf_query = None # Clear the pending status
            st.rerun()

        # 3. Bottom Anchored Chat Input (Renders LAST)
        if user_input := st.chat_input("Ask a question about this document..."):
            # Set the pending query and reload so the spinner renders correctly above the input!
            st.session_state.pending_pdf_query = user_input
            st.rerun()
