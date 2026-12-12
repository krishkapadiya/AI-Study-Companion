import streamlit as st
from src.ai.plan_generator import generate_study_plan

def render():
    # 1. Premium Header
    st.markdown("<h2>📅 AI Study Planner</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#64748B; margin-top:-15px; margin-bottom: 2rem;'>Map out your success with a dynamically generated, personalized curriculum.</p>", unsafe_allow_html=True)

    # 2. Protection Check (Premium Empty State)
    if "active_chunks" not in st.session_state or not st.session_state.active_chunks:
        with st.container(border=True):
            st.write("")
            st.markdown("<div style='text-align: center; padding: 4rem 1rem;'>", unsafe_allow_html=True)
            st.markdown("<span style='font-size: 3rem;'>🗓️</span>", unsafe_allow_html=True)
            st.markdown("<h4 style='color: #475569; margin-top:10px;'>No Study Material Connected</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: #94A3B8; font-size:0.95rem;'>Upload a document in the <b>PDF Q&A</b> tab first to build a customized plan.</p>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        return

    # Connected Status
    st.info(f"📂 **Active Material:** {st.session_state.uploaded_filename}")

    # Initialize state to save the plan so it doesn't disappear
    if "generated_plan" not in st.session_state:
        st.session_state.generated_plan = None

    # 3. Planner Configuration Controls
    with st.container(border=True):
        st.markdown("<h4 style='margin-top:0; color:#0F172A;'>⚙️ Planner Configuration</h4>", unsafe_allow_html=True)
        
        goal = st.text_input(
            "What is your primary study goal?", 
            placeholder="e.g., 'Master Chapter 4 for my midterm'"
        )
        days = st.slider("How many days until your test/deadline?", min_value=1, max_value=30, value=7)
        
        st.write("") # Spacer
        if st.button("Generate My Custom Plan 🚀", type="primary", width='stretch'):
            
            # 🐛 BUG FIX: .strip() removes invisible spaces. 
            # If it's empty after stripping, it stops the AI from running!
            if not goal.strip(): 
                st.warning("⚠️ Please type a valid study goal (letters and numbers, not just spaces)!")
            else:
                with st.spinner("Analyzing your curriculum and mapping out your success..."):
                    # Feed the top chunks for context (adjust slice as needed)
                    context = "\n".join(st.session_state.active_chunks[:5])
                    plan = generate_study_plan(context, goal, days)
                    
                    # Save to session state
                    st.session_state.generated_plan = plan
                    st.toast("Study Plan Generated Successfully!", icon="✅")

    # 4. Display the Generated Plan (Persists across interactions)
    if st.session_state.generated_plan:
        st.write("") # Spacing
        with st.container(border=True):
            st.markdown("<h4 style='margin-top:0; color:#0F172A;'>🏆 Your Master Schedule</h4>", unsafe_allow_html=True)
            st.markdown("---")
            st.markdown(st.session_state.generated_plan)
            
            st.write("")
            
            # FIXED: Removed the nested button bug and updated to width='stretch'
            st.download_button(
                label="Download Plan as TXT 📥",
                data=st.session_state.generated_plan,
                file_name="My_Study_Plan.txt",
                mime="text/plain",
                width='stretch'
            )
