import streamlit as st
import html
import datetime
import textwrap
from fpdf import FPDF
from src.ai.quiz_engine import generate_quiz_from_chunks, diagnose_weaknesses
from database.analytics import save_quiz_metric
from database.users import update_student_score, update_last_quiz_accuracy

# =========================================================
# --- BULLETPROOF PDF REPORT GENERATOR ---
# =========================================================
def create_pdf_report(name, filename, score, total, diagnosis):
    pdf = FPDF()
    pdf.add_page()
    
    # 🛡️ Anti-Crash Text Filter
    def safe_text(text):
        if not text: return ""
        text = str(text)
        replacements = {'”': '"', '“': '"', '’': "'", '‘': "'", '—': '-', '–': '-', '\u2013': '-', '\u2014': '-'}
        for k, v in replacements.items():
            text = text.replace(k, v)
        return text.encode('ascii', 'ignore').decode('ascii')

    # 🛡️ Anti-Crash Word Wrapper
    def write_safe_lines(text, indent=""):
        clean_string = safe_text(text)
        wrapped_lines = textwrap.wrap(clean_string, width=85, break_long_words=True)
        
        for i, line in enumerate(wrapped_lines):
            display_text = f"{indent}{line}" if i == 0 else f"    {line}"
            pdf.cell(0, 8, display_text, ln=True)

    # Header
    pdf.set_font("Helvetica", style="B", size=22)
    pdf.set_text_color(30, 58, 138) 
    pdf.cell(0, 15, safe_text("AI Study Companion - Exam Report"), ln=True, align="C")
    pdf.ln(5)
    
    # Student Details
    pdf.set_font("Helvetica", size=12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, safe_text(f"Student Name: {name}"), ln=True)
    pdf.cell(0, 8, safe_text(f"Exam Material: {filename}"), ln=True)
    pdf.cell(0, 8, safe_text(f"Date Completed: {datetime.datetime.now().strftime('%d %B %Y')}"), ln=True)
    
    # Score Calculation
    acc = (score/total)*100 if total > 0 else 0
    pdf.ln(5)
    pdf.set_font("Helvetica", style="B", size=16)
    if acc >= 80:
        pdf.set_text_color(21, 128, 61) # Green
    elif acc >= 50:
        pdf.set_text_color(180, 83, 9) # Orange
    else:
        pdf.set_text_color(185, 28, 28) # Red
        
    pdf.cell(0, 10, safe_text(f"Final Score: {score} / {total} ({acc:.1f}%)"), ln=True)
    pdf.ln(10)
    
    # AI Diagnosis Section
    pdf.set_font("Helvetica", style="B", size=18)
    pdf.set_text_color(30, 58, 138)
    pdf.cell(0, 10, safe_text("AI Weakness Diagnosis & Review Plan"), ln=True) 
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_font("Helvetica", size=12)
    pdf.set_text_color(0, 0, 0)
    
    if not diagnosis or score == total:
        write_safe_lines("Outstanding performance! You achieved a perfect score. No conceptual weaknesses were detected by the AI.")
    else:
        # Weak Topics
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, safe_text("Identified Weak Areas:"), ln=True)
        pdf.set_font("Helvetica", size=12)
        for topic in diagnosis.get("weak_topics", []):
            write_safe_lines(topic, indent="  - ") 
            
        pdf.ln(5)
        # Recommendations
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.cell(0, 8, safe_text("Targeted Action Plan:"), ln=True)
        pdf.set_font("Helvetica", size=12)
        for rec in diagnosis.get("review_recommendations", []):
            write_safe_lines(rec, indent="  - ") 
            
    # Safely return PDF as bytes
    try:
        return bytes(pdf.output())
    except TypeError:
        return pdf.output(dest='S').encode('latin1')

# =========================================================
# --- SILENT HTML INJECTOR ---
# =========================================================
def inject_custom_html(html_code):
    single_line = html_code.replace('\n', ' ').replace('\r', '')
    safe_html = html.escape(single_line, quote=True)
    st.markdown(f'<iframe srcdoc="{safe_html}" style="display:none; width:0; height:0; border:none; position:absolute; visibility:hidden;"></iframe>', unsafe_allow_html=True)

# =========================================================
# --- POPUP 1: CLEAN & PREMIUM SUCCESS DIALOG ---
# =========================================================
@st.dialog("🏆 Exam Result")
def show_success_dialog(correct, total, diagnosis_data):
    
    percentage = (correct / total) * 100 if total > 0 else 0
    score_color = "#22C55E" if percentage >= 80 else "#F59E0B" if percentage >= 50 else "#EF4444"
    
    st.markdown(f"""
        <div style='text-align:center; padding: 30px 0; background-color: #0F172A; border-radius: 12px; border: 1px solid #1E293B; margin-bottom: 20px;'>
            <div style='font-size: 4rem; margin-bottom: 10px;'>🎓</div>
            <h3 style='color:#94A3B8; margin:0; font-weight: normal; font-size: 1.1rem;'>Final Score</h3>
            <h1 style='color:{score_color}; font-size: 4rem; margin:0; font-weight: 900;'>{correct} <span style='font-size: 2rem; color: #64748B;'>/ {total}</span></h1>
            <p style='color:#64748B; margin-top:10px; font-size:1.1rem;'>Accuracy: {percentage:.1f}%</p>
        </div>
    """, unsafe_allow_html=True)
    
    if correct < total:
        st.info("💡 **AI Analysis Complete:** We have analyzed your incorrect answers. Download your personalized AI Report below to see exactly which topics you need to improve.", icon="🤖")
    else:
        st.success("🌟 Flawless! You have mastered this material!", icon="✅")
        
    st.write("")
    
    pdf_bytes = create_pdf_report(
        st.session_state.user_info.get('first_name', 'Student'),
        st.session_state.uploaded_filename,
        correct, total, diagnosis_data
    )
    
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📄 Download AI Report",
            data=pdf_bytes,
            file_name=f"StudyOS_Report_{datetime.datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )
    with col2:
        if st.button("Return to Setup", use_container_width=True):
            st.session_state.show_success_popup = False
            st.session_state.quiz_questions = []
            st.session_state.answered_status = {}
            st.session_state.ai_diagnosis = None
            st.rerun()

# =========================================================
# --- POPUP 2: EXAM TERMINATED (CHEAT DETECTED) ---
# =========================================================
@st.dialog("🚨 Security Violation Detected")
def show_cheat_dialog():
    st.markdown("""
        <div style='text-align:center; padding: 10px 0;'>
            <div style='font-size: 4rem; margin-bottom: 10px;'>🛑</div>
            <h3 style='color:#EF4444; margin-top:0;'>Exam Terminated</h3>
            <p style='color:#64748B;'>You navigated away from the secure exam window or exited full screen. Your session has been permanently locked and your progress was discarded.</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.write("")
    if st.button("Return to Dashboard", type="primary", width="stretch"):
        st.session_state.cheat_detected = False
        st.session_state.force_dashboard_reload = True
        st.rerun()

# =========================================================
# --- MAIN EXAM LOGIC ---
# =========================================================
def process_exam_submission():
    total_questions = len(st.session_state.quiz_questions)
    if total_questions == 0:
        return False
        
    correct_count = 0
    wrong_questions = []
    
    for i, q in enumerate(st.session_state.quiz_questions):
        user_ans_idx = st.session_state.answered_status.get(f"q_{i}")
        is_correct = False
        
        if user_ans_idx is not None:
            is_correct = (user_ans_idx == q['correct_index'])
            if is_correct:
                correct_count += 1
            else:
                wrong_questions.append({
                    "question": q['question'],
                    "student_chose": q['options'][user_ans_idx],
                    "correct_answer": q['options'][q['correct_index']]
                })
        else:
            wrong_questions.append({
                "question": q['question'],
                "student_chose": "No Answer Selected (Time Up)",
                "correct_answer": q['options'][q['correct_index']]
            })

        # Update Database
        update_student_score(st.session_state.user_info['id'], is_correct)
        
        # Update UI instantly
        st.session_state.user_info['total_questions_attempted'] = st.session_state.user_info.get('total_questions_attempted', 0) + 1
        if is_correct:
            st.session_state.user_info['total_correct_answers'] = st.session_state.user_info.get('total_correct_answers', 0) + 1
            
    diagnosis = None
    if wrong_questions:
        with st.spinner("AI is analyzing your weaknesses..."):
            diagnosis = diagnose_weaknesses(wrong_questions)
            
    save_quiz_metric(st.session_state.user_info['id'], st.session_state.uploaded_filename, total_questions, correct_count)
    update_last_quiz_accuracy(st.session_state.user_info['id'], correct_count, total_questions)
    
    st.session_state.latest_score = correct_count
    st.session_state.latest_total = total_questions
    st.session_state.ai_diagnosis = diagnosis
    st.session_state.show_success_popup = True
    st.session_state.in_secure_exam = False 
    return True

def render():
    if "quiz_questions" not in st.session_state: st.session_state.quiz_questions = []
    if "answered_status" not in st.session_state: st.session_state.answered_status = {}
    if "in_secure_exam" not in st.session_state: st.session_state.in_secure_exam = False
    if "show_success_popup" not in st.session_state: st.session_state.show_success_popup = False
    if "cheat_detected" not in st.session_state: st.session_state.cheat_detected = False
    if "ai_diagnosis" not in st.session_state: st.session_state.ai_diagnosis = None
    if "exam_time_limit" not in st.session_state: st.session_state.exam_time_limit = 300 

    if st.session_state.get('force_dashboard_reload', False):
        st.session_state.force_dashboard_reload = False
        inject_custom_html("<script>window.parent.location.reload();</script>")
        return

    # Clean up interval monitors when showing popups
    if st.session_state.show_success_popup:
        inject_custom_html("<script>if(window.parent.document.fullscreenElement) window.parent.document.exitFullscreen(); window.parent.examActive = false; if(window.parent.examTimer) clearInterval(window.parent.examTimer); if(window.parent.cheatMonitor) clearInterval(window.parent.cheatMonitor); let t = window.parent.document.getElementById('exam-timer-overlay'); if(t) t.remove();</script>")
        show_success_dialog(st.session_state.latest_score, st.session_state.latest_total, st.session_state.ai_diagnosis)
        st.markdown("<h2>🧠 Interactive Quiz Suite</h2>", unsafe_allow_html=True)
        return

    if st.session_state.cheat_detected:
        inject_custom_html("<script>if(window.parent.document.fullscreenElement) window.parent.document.exitFullscreen(); window.parent.examActive = false; if(window.parent.examTimer) clearInterval(window.parent.examTimer); if(window.parent.cheatMonitor) clearInterval(window.parent.cheatMonitor); let t = window.parent.document.getElementById('exam-timer-overlay'); if(t) t.remove();</script>")
        show_cheat_dialog()
        st.markdown("<h2>🧠 Interactive Quiz Suite</h2>", unsafe_allow_html=True)
        return

    # =========================================================
    # MODE 1: SECURE EXAM MODE (BULLETPROOF ANTI-CHEAT)
    # =========================================================
    if st.session_state.in_secure_exam:
        
        # 1. Hide Sidebar & Block printing via CSS
        st.markdown("""
            <style>
            [data-testid="stSidebar"] {display: none !important;}
            [data-testid="collapsedControl"] {display: none !important;} 
            header {visibility: hidden !important;}
            .stApp * { -webkit-user-select: none !important; -moz-user-select: none !important; -ms-user-select: none !important; user-select: none !important; }
            @media print { html, body { display: none !important; background: black; } }
            </style>
        """, unsafe_allow_html=True)

        with st.sidebar:
            if st.button("TRIGGER_CHEAT_ACTION"):
                st.session_state.cheat_detected = True
                st.session_state.in_secure_exam = False
                st.session_state.quiz_questions = [] 
                st.session_state.answered_status = {}
                st.rerun()
                
            if st.button("TRIGGER_AUTO_SUBMIT"):
                if process_exam_submission():
                    st.rerun()
                else:
                    st.session_state.answered_status["q_0"] = -1 
                    process_exam_submission()
                    st.rerun()
        
        time_limit = st.session_state.exam_time_limit
        
        # 2. INJECT ACTIVE MONITORING SCRIPT
        inject_custom_html(f"""
        <script>
        const parentDoc = window.parent.document;
        const parentWin = window.parent;

        /* ANTI-COPY & ANTI-SCREENSHOT SCRIPT */
        if (!parentWin.antiCopyAttached) {{
            parentDoc.addEventListener('contextmenu', event => event.preventDefault()); 
            
            parentDoc.addEventListener('keydown', function(e) {{
                /* Block Copy, Paste, Cut, Select All */
                if ((e.ctrlKey || e.metaKey) && (e.key === 'c' || e.key === 'C' || e.key === 'v' || e.key === 'V' || e.key === 'x' || e.key === 'X' || e.key === 'a' || e.key === 'A')) e.preventDefault(); 
            }});
            
            /* Attempt to clear clipboard on PrintScreen key to block screenshots */
            parentDoc.addEventListener('keyup', (e) => {{
                if (e.key === 'PrintScreen' || e.key === 'Meta') {{
                    navigator.clipboard.writeText('');
                }}
            }});

            parentDoc.addEventListener('copy', e => e.preventDefault());
            parentDoc.addEventListener('paste', e => e.preventDefault());
            parentDoc.addEventListener('cut', e => e.preventDefault());
            parentWin.antiCopyAttached = true;
        }}

        /* CHEAT TERMINATION */
        function triggerCheatWarning() {{
            if (!parentWin.cheatTriggered) {{
                parentWin.cheatTriggered = true; 
                const buttons = Array.from(parentDoc.querySelectorAll('button'));
                const cheatBtn = buttons.find(b => b.textContent && b.textContent.includes('TRIGGER_CHEAT_ACTION'));
                if (cheatBtn) cheatBtn.click();
            }}
        }}

        /* FULL SCREEN INITIATOR & TIMERS */
        if (!parentDoc.getElementById("fs-init-overlay") && !parentDoc.fullscreenElement && parentDoc.getElementById("quiz-active-flag")) {{
            let overlay = parentDoc.createElement("div");
            overlay.id = "fs-init-overlay";
            overlay.style.cssText = "position:fixed; top:0; left:0; width:100vw; height:100vh; background-color:#0F172A; z-index:999999999; display:flex; flex-direction:column; justify-content:center; align-items:center;";
            overlay.innerHTML = "<div style='font-size:5rem; margin-bottom:20px;'>🖥️</div><h1 style='color:#F8FAFC; font-size:2.5rem; margin-bottom:10px;'>Full Screen Required</h1><p style='color:#94A3B8; font-size:1.1rem; margin-bottom:30px;'>This secure exam will hide your tabs and start your <b>live timer</b>.</p><button id='fs-btn' style='padding:15px 40px; font-size:1.2rem; background-color:#2563eb; color:white; border:none; border-radius:10px; cursor:pointer; font-weight:bold;'>Launch Secure Exam</button>";
            parentDoc.body.appendChild(overlay);

            parentDoc.getElementById("fs-btn").addEventListener("click", () => {{
                let docEl = parentDoc.documentElement;
                if (docEl.requestFullscreen) docEl.requestFullscreen();
                else if (docEl.webkitRequestFullscreen) docEl.webkitRequestFullscreen();
                
                overlay.remove();
                parentWin.cheatTriggered = false; 
                
                setTimeout(() => {{ 
                    parentWin.examActive = true; 
                    
                    /* START VISUAL TIMER */
                    let timeLeft = {time_limit};
                    let timerDiv = parentDoc.createElement('div');
                    timerDiv.id = 'exam-timer-overlay';
                    timerDiv.style.cssText = 'position:fixed; top:20px; right:30px; background-color:#1E293B; color:#F8FAFC; padding:10px 20px; font-size:1.5rem; font-weight:bold; border-radius:8px; border:2px solid #3B82F6; z-index:99999999; box-shadow: 0 4px 10px rgba(0,0,0,0.5);';
                    parentDoc.body.appendChild(timerDiv);

                    if(parentWin.examTimer) clearInterval(parentWin.examTimer);
                    parentWin.examTimer = setInterval(() => {{
                        if (!parentWin.examActive) return; 
                        
                        let m = Math.floor(timeLeft / 60).toString().padStart(2, '0');
                        let s = (timeLeft % 60).toString().padStart(2, '0');
                        timerDiv.innerHTML = `⏱️ Time Left: ${{m}}:${{s}}`;
                        
                        if (timeLeft <= 0) {{
                            clearInterval(parentWin.examTimer);
                            timerDiv.innerHTML = "⏱️ TIME UP!";
                            timerDiv.style.borderColor = "#EF4444";
                            timerDiv.style.color = "#EF4444";
                            
                            const btns = Array.from(parentDoc.querySelectorAll('button'));
                            const autoBtn = btns.find(b => b.textContent && b.textContent.includes('TRIGGER_AUTO_SUBMIT'));
                            if (autoBtn) autoBtn.click();
                        }}
                        timeLeft--;
                    }}, 1000);

                    /* START BULLETPROOF ACTIVE CHEAT MONITOR */
                    /* Checks every 500ms to guarantee they haven't bypassed the event listeners */
                    if(parentWin.cheatMonitor) clearInterval(parentWin.cheatMonitor);
                    parentWin.cheatMonitor = setInterval(() => {{
                        if (parentWin.examActive && parentDoc.getElementById("quiz-active-flag")) {{
                            let isFull = parentDoc.fullscreenElement || parentDoc.webkitFullscreenElement || parentDoc.mozFullScreenElement;
                            let isHidden = parentDoc.hidden || parentDoc.visibilityState === 'hidden';
                            
                            /* If they dropped out of fullscreen or swapped tabs, INSTANT fail */
                            if (!isFull || isHidden) {{
                                triggerCheatWarning();
                            }}
                        }}
                    }}, 500);

                }}, 500); 
            }});
        }}
        </script>
        """)

        st.markdown("<div id='quiz-active-flag' style='display:none;'></div>", unsafe_allow_html=True)

        st.markdown("""
            <div style='background-color: rgba(239, 68, 68, 0.1); border: 1px solid #EF4444; border-radius: 12px; padding: 20px; text-align:center; margin-bottom: 30px;'>
                <h2 style='color:#EF4444; margin:0;'>🔒 SECURE EXAM IN PROGRESS</h2>
                <p style='color:#FCA5A5; margin-top:5px; margin-bottom:0;'>Exam will auto-submit when the timer reaches zero. Tab swapping and screenshots are monitored.</p>
            </div>
        """, unsafe_allow_html=True)
        
        for idx, q_data in enumerate(st.session_state.quiz_questions):
            with st.container(border=True):
                st.markdown(f"<h5 style='color:#1E293B; margin-top:0;'>Question {idx + 1}</h5>", unsafe_allow_html=True)
                st.markdown(f"**{q_data['question']}**")
                
                q_id = f"q_{idx}"
                user_choice = st.radio(
                    "Select your answer:", q_data['options'], key=f"radio_{q_id}", index=None,
                    disabled=q_id in st.session_state.answered_status, label_visibility="collapsed"
                )
                
                if q_id not in st.session_state.answered_status and user_choice is not None:
                    choice_idx = q_data['options'].index(user_choice)
                    st.session_state.answered_status[q_id] = choice_idx
                    st.rerun()

        st.markdown("---")
        if st.button("🏁 Submit Exam Now", type="primary", width='stretch'):
            if len(st.session_state.answered_status) == 0:
                st.warning("You must answer at least one question to finish the exam!")
            else:
                if process_exam_submission():
                    st.rerun()

    # =========================================================
    # MODE 2: NORMAL SETUP MODE
    # =========================================================
    else:
        st.markdown(f"<h2>🧠 Interactive Quiz Suite</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color:#64748B; margin-top:-15px; margin-bottom: 2rem;'>Convert your uploaded materials into live practice exams.</p>", unsafe_allow_html=True)

        if "active_chunks" not in st.session_state or not st.session_state.active_chunks:
            with st.container(border=True):
                st.write("")
                st.markdown("<div style='text-align: center; padding: 4rem 1rem;'><span style='font-size: 3rem;'>📝</span><h4 style='color: #475569; margin-top:10px;'>No Material Loaded</h4><p style='color: #94A3B8; font-size:0.95rem;'>Please head over to the <b>PDF Q&A</b> tab first and upload a file to generate a quiz.</p></div>", unsafe_allow_html=True)
            return

        st.info(f"📂 **Active Material:** {st.session_state.uploaded_filename}")

        if not st.session_state.quiz_questions:
            with st.container(border=True):
                st.markdown("<h4 style='margin-top:0; color:#0F172A;'>⚙️ Exam Configuration</h4>", unsafe_allow_html=True)
                
                conf_col1, conf_col2 = st.columns(2, gap="large")
                with conf_col1:
                    num_q = st.slider("Number of questions:", min_value=1, max_value=10, value=5)
                with conf_col2:
                    diff_selection = st.selectbox("Select Difficulty Level:", ["🟢 Easy", "🟡 Medium", "🔴 Hard"])
                
                selected_difficulty = diff_selection.split(" ")[1]
                
                st.write("") 
                if st.button("Generate Secure Exam ⚡", type="primary", width='stretch'):
                    with st.spinner(f"Building your {selected_difficulty} exam securely..."):
                        new_questions = generate_quiz_from_chunks(
                            st.session_state.active_chunks, 
                            st.session_state.uploaded_filename,
                            num_questions=num_q,
                            difficulty=selected_difficulty 
                        )
                        if new_questions:
                            st.session_state.quiz_questions = new_questions
                            st.session_state.answered_status = {} 
                            st.session_state.exam_time_limit = num_q * 60 
                            st.rerun()
                        else:
                            st.error("Failed to build quiz. Try again.")
                            
        else:
            with st.container(border=True):
                st.markdown(f"""
                    <div style='text-align:center; padding: 20px 10px 10px 10px;'>
                        <span style='font-size: 4rem;'>🛡️</span>
                        <h3 style='color:#F8FAFC; margin-bottom: 5px;'>Exam Ready</h3>
                        <p style='color:#94A3B8; font-size: 1.05rem; margin-bottom: 25px;'>Your <b>{len(st.session_state.quiz_questions)} question</b> exam has been generated.</p>
                    </div>
                    
                    <div style='background-color: rgba(245, 158, 11, 0.05); border-left: 4px solid #F59E0B; padding: 20px; margin-bottom: 30px; border-radius: 4px;'>
                        <h4 style='color: #FBBF24; margin-top: 0; margin-bottom: 12px; font-size: 1.1rem;'>⚠️ Security & Timer Rules</h4>
                        <ul style='color: #E2E8F0; font-size: 0.95rem; margin-bottom: 0; padding-left: 20px; line-height: 1.6;'>
                            <li><b>You will have exactly {len(st.session_state.quiz_questions)} minutes. The exam auto-submits when time is up.</b></li>
                            <li><b>The exam forces your browser into Full Screen Mode.</b></li>
                            <li><b>Do not switch tabs, exit Full Screen, or minimize your browser.</b></li>
                            <li style='color: #FCA5A5; margin-top: 5px;'><i>Any violation will result in immediate exam termination.</i></li>
                        </ul>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button("Start Timer & Enter Secure Exam 🔒", type="primary", width='stretch'):
                    st.session_state.in_secure_exam = True
                    st.rerun()
                    
                st.write("")
                if st.button("Cancel & Discard Exam", width='stretch'):
                    st.session_state.quiz_questions = []
                    st.rerun()
