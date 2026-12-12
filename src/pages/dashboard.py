import streamlit as st
import pandas as pd
import plotly.express as px
import random 
from database.users import get_student_stats 

def render():
    # ==========================================
    # --- PURE CSS: MODERN DARK SLATE (NO COLOR CHANGES) ---
    # ==========================================
    st.markdown("""
        <style>
        /* 1. App Background */
        .stApp {
            background-color: #0F172A;
        }
        
        /* 2. Global Text Colors */
        h1, h2, h3, h4, h5, p, span {
            color: #F8FAFC !important;
        }

        /* 3. BULLETPROOF METRIC CARDS WITH HOVER EFFECT */
        [data-testid="stMetric"] {
            background-color: #1E293B !important; 
            border: 1px solid #334155 !important; 
            border-left: 4px solid #6366F1 !important; 
            border-radius: 12px !important;
            padding: 15px 20px !important;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2) !important;
            transition: transform 0.3s ease, box-shadow 0.3s ease !important;
        }
        
        /* Smooth float effect on hover */
        [data-testid="stMetric"]:hover {
            transform: translateY(-5px) !important;
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.4) !important;
        }
        
        /* Metric Labels */
        [data-testid="stMetricLabel"] > div {
            color: #94A3B8 !important; 
            font-weight: 600 !important;
            letter-spacing: 0.5px;
        }
        
        /* Metric Values */
        [data-testid="stMetricValue"] > div {
            color: #FFFFFF !important; 
            font-size: 2.4rem !important;
            font-weight: 800 !important;
        }

        /* 4. Chart Container Borders */
        [data-testid="stVerticalBlock"] > [style*="border"] {
            border-color: #334155 !important;
            background-color: #1E293B !important;
            border-radius: 16px !important;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2) !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. Check Auth
    if 'user_info' not in st.session_state or not st.session_state.user_info:
        st.warning("Please log in to view your personal dashboard.")
        return

    user_info = st.session_state.user_info
    user_id = user_info['id']
    first_name = user_info.get('first_name', 'Student')
    
    # 2. Fetch stats safely (NOW INCLUDES LAST QUIZ ACCURACY)
    try:
        stats = get_student_stats(user_id)
        total = stats.get('total_attempted', 0)
        correct = stats.get('total_correct', 0)
        last_quiz_acc = stats.get('last_quiz_accuracy', None)
    except Exception:
        total = 0
        correct = 0
        last_quiz_acc = None
        
    accuracy = (correct / total * 100) if total > 0 else 0.0

    # Calculate the Delta for the progress arrow
    delta_text = None
    if last_quiz_acc is not None and total > 0:
        # Calculate the difference between latest score and overall average
        acc_change = last_quiz_acc - accuracy
        delta_text = f"{acc_change:.1f}% on latest"

    # ==========================================
    # --- MODERN HERO BANNER ---
    # ==========================================
    quotes = [
        "The expert in anything was once a beginner. Keep pushing.",
        "Success is the sum of small efforts, repeated day in and day out.",
        "Don't watch the clock; do what it does. Keep going.",
        "The future depends on what you do today. Make it count.",
        "It always seems impossible until it's done."
    ]
    todays_quote = random.choice(quotes)

    # A beautiful, wide welcome card that combines the greeting and motivation
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%); border: 1px solid #334155; border-radius: 16px; padding: 2rem; margin-bottom: 2.5rem; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.3);">
            <h1 style="color: #F8FAFC; margin-top: 0; margin-bottom: 0.5rem; font-size: 2.2rem; font-weight: 800;">
                Welcome back, {first_name}! 👋
            </h1>
            <p style="color: #94A3B8; font-size: 1.1rem; margin-bottom: 1.5rem;">
                Here is your learning overview for today.
            </p>
            <div style="background-color: rgba(99, 102, 241, 0.1); border-left: 4px solid #6366F1; padding: 1rem 1.5rem; border-radius: 0 8px 8px 0;">
                <p style="color: #E2E8F0; font-style: italic; margin: 0; font-size: 1.05rem;">
                    "{todays_quote}"
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # ==========================================
    # --- METRICS ROW ---
    # ==========================================
    col1, col2, col3 = st.columns(3, gap="medium")
    
    col1.metric(label="QUESTIONS ATTEMPTED", value=total)
    col2.metric(label="CORRECT ANSWERS", value=correct)
    
    # ADDED THE DELTA PARAMETER HERE!
    col3.metric(label="OVERALL ACCURACY", value=f"{accuracy:.1f}%", delta=delta_text)

    st.write("")
    st.write("")

    # ==========================================
    # --- VISUALS & INSIGHTS ---
    # ==========================================
    if total > 0:
        # Using a 60/40 split column layout for a more modern web feel
        chart_col, insight_col = st.columns([1.5, 1], gap="large")
        
        with chart_col:
            with st.container(border=True):
                st.markdown("<h4 style='margin-bottom:0; color:#F8FAFC;'>Accuracy Breakdown</h4>", unsafe_allow_html=True)
                st.markdown("<p style='color:#94A3B8; font-size: 0.9rem; margin-top:0;'>Your performance across all quizzes.</p>", unsafe_allow_html=True)
                
                chart_data = pd.DataFrame({
                    'Status': ['Correct', 'Incorrect'],
                    'Count': [correct, total - correct]
                })
                
                # Dark Mode Donut Chart
                fig = px.pie(
                    chart_data, 
                    values='Count', 
                    names='Status', 
                    hole=0.65,
                    color='Status', 
                    color_discrete_map={
                        'Correct': '#6366F1',   # Indigo
                        'Incorrect': "#334155"  # Muted slate
                    }
                )
                
                fig.update_traces(
                    textposition='inside', 
                    textinfo='percent', 
                    marker=dict(line=dict(color='#1E293B', width=4)) # Dark borders between slices
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", 
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC"), 
                    legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
                    margin=dict(t=10, b=10, l=0, r=0),
                    height=300
                )
                
                # FIXED: Updated use_container_width to width='stretch'
                st.plotly_chart(fig, width='stretch')
                
        with insight_col:
            # Dynamic AI Insight Box
            if accuracy >= 80:
                insight_msg = "Outstanding! You have a deep understanding of the material. Keep challenging yourself."
                insight_icon = "🔥"
                insight_color = "#10B981" # Emerald Green for excellent
            elif accuracy >= 50:
                insight_msg = "Good solid progress! A little more focused practice will make you an expert."
                insight_icon = "📈"
                insight_color = "#F59E0B" # Amber for moderate
            else:
                insight_msg = "Every expert started here. Review your notes and try generating a few more quizzes!"
                insight_icon = "🌱"
                insight_color = "#3B82F6" # Blue for learning
                
            st.markdown(f"""
                <div style="background-color: #1E293B; border: 1px solid #334155; border-radius: 16px; padding: 1.8rem; height: 100%; display: flex; flex-direction: column; justify-content: center; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2);">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">{insight_icon}</div>
                    <h4 style="color: #F8FAFC; margin-bottom: 0.5rem; margin-top: 0;">Performance Insights</h4>
                    <p style="color: #94A3B8; font-size: 1.05rem; line-height: 1.6;">{insight_msg}</p>
                    <hr style="border-color: #334155; margin: 1.5rem 0;">
                    <div style="display: flex; align-items: center; justify-content: space-between;">
                        <span style="color: #94A3B8; font-size: 0.9rem; font-weight: 600;">Current Accuracy Level</span>
                        <span style="background-color: {insight_color}20; color: {insight_color}; padding: 4px 12px; border-radius: 20px; font-weight: 700; font-size: 0.85rem;">
                            {accuracy:.0f}%
                        </span>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
    else:
        # Empty State
        with st.container(border=True):
            st.write("")
            st.markdown(
                """
                <div style='text-align: center; padding: 4rem 1rem;'>
                    <span style='font-size: 3.5rem;'>📈</span>
                    <h3 style='margin-top:15px; color:#F8FAFC;'>No Activity Data Yet</h3>
                    <p style='color: #94A3B8 !important; font-size:1.1rem; max-width: 400px; margin: 0 auto;'>Head over to the <b>Quiz</b> section to take your first test and populate your dashboard.</p>
                </div>
                """, 
                unsafe_allow_html=True
            )
