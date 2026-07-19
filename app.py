import streamlit as st
import time
import os
from database.users import verify_user, create_user, reset_password
from database.db import init_db
from src.auth.session import init_session, logout_user, login_user
from src.utils.validators import is_valid_email, is_valid_password, is_valid_phone
from streamlit_option_menu import option_menu

# 1. Page Config
st.set_page_config(page_title="Study OS", page_icon="🧠", layout="centered")

# Initialize state for navigating within the auth card
if 'auth_view' not in st.session_state:
    st.session_state.auth_view = "Sign In"

# Helper function to find the images inside asset or assets folder
def find_image(possible_names):
    for name in possible_names:
        # Check standard, asset/, and assets/ paths
        paths_to_check = [
            name,
            os.path.join("asset", name),
            os.path.join("assets", name)
        ]
        for path in paths_to_check:
            if os.path.exists(path):
                return path
    return None

# ==========================================
# --- NEW: LOGOUT POPUP FUNCTION ---
# ==========================================
@st.dialog("🚪 Confirm Logout")
def logout_confirmation_popup():
    st.markdown("<p style='font-size: 1.1rem; color: #475569;'>Are you sure you want to securely log out of Study OS?</p>", unsafe_allow_html=True)
    st.write("") # Spacer
    
    col1, col2 = st.columns(2)
    with col1:
        # Cancel button closes the popup automatically when clicked
        if st.button("Cancel", width="stretch"):
            st.rerun()
            
    with col2:
        # Confirm button safely triggers your logout_user function
        if st.button("Yes, Log Out", type="primary", width="stretch"):
            logout_user()
            st.rerun()

# --- INITIALIZATION ---
db_connected = init_db()
init_session()

if not db_connected:
    st.error("🔌 **Database Connection Failed:** Please ensure your IP is whitelisted in MongoDB Atlas.")

# ==========================================
# --- IMMERSIVE AUTHENTICATION UI ---
# ==========================================
if not st.session_state.logged_in:
    
    # CSS applies ONLY when the user is logged out (Prevents the white dashboard bug)
    st.markdown("""
        <style>
        /* Hide top header and menu */
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        section[data-testid='stSidebar'] {display: none;}

        /* Overall Page Background */
        .stApp {
            background-color: #f3f4f6; 
        }

        /* ----------------------------------------------------
           ANIMATIONS
           ---------------------------------------------------- */
        @keyframes fadeSlideUp {
            0% { opacity: 0; transform: translateY(40px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        @keyframes fadeIn {
            0% { opacity: 0; }
            100% { opacity: 1; }
        }

        /* ----------------------------------------------------
           THE SPLIT CARD MAGIC
           ---------------------------------------------------- */
        /* Target the main Card Container */
        [data-testid="block-container"] > div > div > div[data-testid="stHorizontalBlock"]:first-of-type {
            background-color: #ffffff;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.08);
            gap: 0px !important; 
            align-items: stretch;
            margin-top: 4vh;
            animation: fadeSlideUp 0.8s ease-out forwards;
            overflow: hidden; 
        }

        /* Left Column (The Illustration Panel) */
        [data-testid="block-container"] > div > div > div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="column"]:nth-of-type(1) {
            background-color: #dbeafe; /* Light Blue */
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 3rem 2rem !important;
            animation: fadeIn 1s ease-in forwards;
        }
        
        /* Force elements inside left panel to stay tightly packed */
        [data-testid="column"]:nth-of-type(1) [data-testid="stVerticalBlock"] {
            justify-content: center !important;
            align-items: center !important;
            gap: 0px !important; 
        }

        /* Right Column (The Form Panel) */
        [data-testid="block-container"] > div > div > div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="column"]:nth-of-type(2) {
            background-color: #ffffff;
            padding: 3rem 4rem !important;
            display: flex;
            flex-direction: column;
            justify-content: center;
            animation: fadeIn 1.2s ease-in forwards;
        }

        /* Seamless image blend into the blue panel background */
        [data-testid="stImage"] img {
            mix-blend-mode: multiply;
            border-radius: 12px;
            margin-bottom: 0px !important;
        }

        /* ----------------------------------------------------
           INPUTS & BUTTONS STYLING
           ---------------------------------------------------- */
        h2 { color: #111827 !important; font-family: 'Inter', sans-serif; font-weight: 800; margin-bottom: 0.2rem;}
        p { color: #6b7280 !important; font-size: 0.95rem; }

        /* Input Fields */
        .stTextInput label p {
            color: #374151 !important;
            font-weight: 600 !important;
            font-size: 0.9rem;
        }
        .stTextInput input {
            border-radius: 10px;
            border: 1.5px solid #e5e7eb;
            padding: 12px 16px;
            background-color: #f9fafb;
            color: #111827;
            transition: all 0.3s ease;
        }
        .stTextInput input:focus {
            border-color: #2563eb;
            box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.1);
            background-color: #ffffff;
        }

        /* Primary Button */
        button[kind="primary"] {
            background-color: #2563eb;
            color: white;
            border-radius: 10px;
            padding: 0.6rem;
            font-weight: 700;
            border: none;
            width: 100%;
            transition: all 0.3s ease;
        }
        button[kind="primary"]:hover { background-color: #1d4ed8; transform: translateY(-2px); }

        /* Secondary Buttons */
        button[kind="secondary"] {
            background-color: transparent;
            color: #4b5563;
            border-radius: 10px;
            padding: 0.6rem;
            font-weight: 600;
            border: 1px solid #d1d5db;
            width: 100%;
            transition: all 0.3s ease;
        }
        button[kind="secondary"]:hover {
            background-color: #f3f4f6;
            color: #111827;
        }
        
        [data-testid="stForm"] { border: none !important; padding: 0 !important; }
        </style>
    """, unsafe_allow_html=True)
    
    # Split-card layout config
    card_col1, card_col2 = st.columns([0.45, 0.55])
    
    # --- LEFT SIDE: DYNAMIC ILLUSTRATION ---
    with card_col1:
        if st.session_state.auth_view == "Sign In":
            login_img = find_image([
                "login_image.jpeg", 
                "login_image.jpg", 
                "login_image.png",
                "Download 3d male character sitting on a sofa and working on a laptop with thinking pose for free.jpeg"
            ])
            if login_img:
                st.image(login_img, width="stretch")
            else:
                st.markdown("<div style='font-size: 6rem; text-align:center;'>👨‍💻</div>", unsafe_allow_html=True)
            st.markdown("<h2 style='text-align:center; color:#1e3a8a !important; margin-top: -30px !important; margin-bottom: 0px !important; padding:0;'>Welcome Back!</h2>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#3b82f6 !important; font-weight:500; margin-top: 5px !important; margin-bottom: 0px !important;'>Pick up right where you left off.</p>", unsafe_allow_html=True)
            
        elif st.session_state.auth_view == "Register":
            register_img = find_image([
                "register_image.jpeg", 
                "register_image.jpg", 
                "register_image.png",
                "Crack the Code to Digital Growth 📈.jpeg"
            ])
            if register_img:
                st.image(register_img, width="stretch")
            else:
                st.markdown("<div style='font-size: 6rem; text-align:center;'>🚀</div>", unsafe_allow_html=True)
            st.markdown("<h2 style='text-align:center; color:#1e3a8a !important; margin-top: -30px !important; margin-bottom: 0px !important; padding:0;'>Join Study OS</h2>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#3b82f6 !important; font-weight:500; margin-top: 5px !important; margin-bottom: 0px !important;'>Crack the code to digital growth.</p>", unsafe_allow_html=True)
            
        elif st.session_state.auth_view == "Reset Password":
            st.markdown("<div style='font-size: 6rem; text-align:center;'>🔐</div>", unsafe_allow_html=True)
            st.markdown("<h2 style='text-align:center; color:#1e3a8a !important; margin-top: -30px !important; margin-bottom: 0px !important; padding:0;'>Secure Account</h2>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#3b82f6 !important; font-weight:500; margin-top: 5px !important; margin-bottom: 0px !important;'>Let's get you back inside safely.</p>", unsafe_allow_html=True)
        
    # --- RIGHT SIDE: DYNAMIC FORMS ---
    with card_col2:
        
        # --- VIEW 1: LOGIN ---
        if st.session_state.auth_view == "Sign In":
            st.markdown("<h2>Sign In</h2>", unsafe_allow_html=True)
            st.markdown("<p style='margin-bottom: 2rem;'>Enter your details to proceed.</p>", unsafe_allow_html=True)
            
            with st.form("login_form"):
                email = st.text_input("* Email", placeholder="Enter your email")
                password = st.text_input("* Password", type="password", placeholder="Enter your password")
                
                st.write("") 
                submit = st.form_submit_button("Sign In", type="primary", width='stretch')
                
                if submit:
                    if not email or not password:
                        st.error("Please fill in both fields.")
                    else:
                        user = verify_user(email, password)
                        if user:
                            st.toast("Welcome back!", icon="✅")
                            time.sleep(0.5)
                            login_user(user)
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")
            
            st.write("")
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                # FIXED: use_container_width=True -> width='stretch'
                if st.button("Forgot Password?", width='stretch'):
                    st.session_state.auth_view = "Reset Password"
                    st.rerun()
            with btn_col2:
                # FIXED: use_container_width=True -> width='stretch'
                if st.button("Create an account", width='stretch'):
                    st.session_state.auth_view = "Register"
                    st.rerun()

        # --- VIEW 2: REGISTER ---
        elif st.session_state.auth_view == "Register":
            st.markdown("<h2>Create Account</h2>", unsafe_allow_html=True)
            st.markdown("<p style='margin-bottom: 1.5rem;'>Your intelligent learning companion awaits.</p>", unsafe_allow_html=True)
            
            with st.form("register_form"):
                c1, c2 = st.columns(2)
                with c1: first_name = st.text_input("* First Name")
                with c2: last_name = st.text_input("* Last Name")
                
                email = st.text_input("* Email")
                phone = st.text_input("* Phone Number")
                
                c3, c4 = st.columns(2)
                with c3: password = st.text_input("* Password", type="password")
                with c4: confirm_password = st.text_input("* Confirm", type="password")
                
                st.write("")
                # FIXED: use_container_width=True -> width='stretch'
                submit = st.form_submit_button("Register", type="primary", width='stretch')
                
                if submit:
                    if not first_name or not last_name or not email or not phone or not password or not confirm_password:
                        st.error("⚠️ All fields are required.")
                    elif not is_valid_email(email):
                        st.error("⚠️ Please enter a valid email.")
                    elif not is_valid_phone(phone):
                        st.error("⚠️ Phone must be 10 digits.")
                    elif not is_valid_password(password):
                        st.error("⚠️ Password: Start with Capital, '@' in middle, end with number.")
                    elif password != confirm_password:
                        st.error("⚠️ Passwords do not match.")
                    else:
                        if create_user(first_name, last_name, email, phone, password):
                            st.toast("Account created successfully!", icon="✅")
                            time.sleep(1.5)
                            st.session_state.auth_view = "Sign In"
                            st.rerun()
                        else:
                            st.error("⚠️ Email already registered.")
            
            # FIXED: use_container_width=True -> width='stretch'
            if st.button("Back to Sign In", width='stretch'):
                st.session_state.auth_view = "Sign In"
                st.rerun()

        # --- VIEW 3: RESET PASSWORD ---
        elif st.session_state.auth_view == "Reset Password":
            st.markdown("<h2>Reset Password</h2>", unsafe_allow_html=True)
            st.markdown("<p style='margin-bottom: 2rem;'>Verify your details to update.</p>", unsafe_allow_html=True)
            
            with st.form("reset_form"):
                verify_email = st.text_input("* Registered Email")
                verify_phone = st.text_input("* Registered Phone")
                updated_password = st.text_input("* New Password", type="password")
                
                st.write("")
                # FIXED: use_container_width=True -> width='stretch'
                submit = st.form_submit_button("Update Password", type="primary", width='stretch')
                
                if submit:
                    if not verify_email or not verify_phone or not updated_password:
                        st.error("⚠️ All fields are required.")
                    elif not is_valid_password(updated_password):
                        st.error("⚠️ Password: Start with Capital, '@' in middle, end with number.")
                    else:
                        if reset_password(verify_email, verify_phone, updated_password):
                            st.toast("Password changed successfully!", icon="✅")
                            time.sleep(1.5)
                            st.session_state.auth_view = "Sign In"
                            st.rerun()
                        else:
                            st.error("⚠️ Verification failed. Data does not match.")
                            
            # FIXED: use_container_width=True -> width='stretch'
            if st.button("Back to Sign In", width='stretch'):
                st.session_state.auth_view = "Sign In"
                st.rerun()

# ==========================================
# --- MAIN APP ROUTER (LOGGED IN) ---
# ==========================================

else:
    # 1. Build the Premium Sidebar
    with st.sidebar:
        # App Branding
        st.markdown("<h2 style='color:#0F172A; margin-bottom: 0;'>🧠 Study OS</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='color:#64748B; font-size: 0.9rem; margin-top: 0;'>Welcome, {st.session_state.user_info.get('first_name', 'Student')}</p>", unsafe_allow_html=True)
        
        st.write("") # Spacer
        
        # The Vertical Navigation Menu (Added Profile back here)
        selected_page = option_menu(
            menu_title=None, 
            options=["Dashboard", "Profile", "AI Tutor", "PDF Q&A", "Quiz", "Study Plan"],
            icons=["grid", "person", "robot", "file-earmark-pdf", "patch-question", "calendar-check"],
            default_index=0,
            styles={
                "container": {
                    "padding": "0px !important", 
                    "background-color": "transparent"
                },
                "icon": {
                    "color": "#64748B", 
                    "font-size": "1.1rem"
                }, 
                "nav-link": {
                    "font-size": "0.95rem", 
                    "text-align": "left", 
                    "margin": "4px 0px", 
                    "color": "#475569",
                    "border-radius": "8px",
                    "padding": "12px 15px",
                    "background-color": "transparent"
                },
                "nav-link-selected": {
                    "background-color": "#EFF6FF !important", 
                    "color": "#2563EB !important",            
                    "font-weight": "600",
                    "border": "1px solid #BFDBFE"
                },
            }
        )
        
        st.markdown("<br><br><br>", unsafe_allow_html=True) # Push logout to bottom
        st.markdown("---")
        
        # --- MODIFIED LOGOUT BUTTON ---
        if st.button("Logout 🚪", width='stretch'):
            logout_confirmation_popup() # Call the new popup instead of instantly logging out!

    # 2. Page Routing Logic based on Sidebar selection
    with st.container():
        st.write("") # Top padding
        
        if selected_page == "Dashboard":
            import src.pages.dashboard as dashboard
            dashboard.render()
            
        elif selected_page == "Profile":
            import src.pages.profile as profile
            profile.render()
            
        elif selected_page == "AI Tutor":
            import src.pages.ai_tutor as ai_tutor
            ai_tutor.render()
            
        elif selected_page == "PDF Q&A":
            import src.pages.pdf_qa as pdf_qa
            pdf_qa.render()
            
        elif selected_page == "Quiz":
            import src.pages.quiz_generator as quiz_generator
            quiz_generator.render()
            
        elif selected_page == "Study Plan":
            import src.pages.study_plan as study_plan
            study_plan.render()