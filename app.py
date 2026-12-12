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
# --- LOGOUT POPUP FUNCTION ---
# ==========================================
@st.dialog("🚪 Confirm Logout")
def logout_confirmation_popup():
    st.markdown("<p style='font-size: 1.1rem; color: #475569;'>Are you sure you want to securely log out of Study OS?</p>", unsafe_allow_html=True)
    st.write("") # Spacer
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Cancel", width="stretch"):
            st.rerun()
            
    with col2:
        if st.button("Yes, Log Out", type="primary", width="stretch"):
            logout_user()
            st.rerun()

# --- INITIALIZATION ---
db_connected = init_db()
init_session()

if not db_connected:
    st.error("🔌 **Database Connection Failed:** Please ensure your IP is whitelisted in MongoDB Atlas.")

# ==========================================
# --- IMMERSIVE SPLIT-SCREEN UI (FIXED) ---
# ==========================================
if not st.session_state.logged_in:
    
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

        /* Target the main container to push it down and limit width */
        [data-testid="block-container"] {
            padding-top: 6vh;
            max-width: 1100px; 
        }

        /* ----------------------------------------------------
           THE SPLIT CARD MAGIC (BULLETPROOF FIX)
           ---------------------------------------------------- */
        /* Remove gap between main columns to make them touch perfectly */
        [data-testid="stHorizontalBlock"] {
            gap: 0 !important; 
        }
        /* Restore gap for inner form inputs (First Name, Last Name) */
        form [data-testid="stHorizontalBlock"] {
            gap: 1rem !important; 
        }

        /* Left Side (Image & Text Box) */
        div[data-testid="column"]:nth-child(1) {
            background-color: #f8fafc !important; /* Premium light blue-grey */
            border-radius: 24px 0 0 24px !important;
            border: 1px solid #e2e8f0 !important;
            border-right: none !important;
            padding: 3rem !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
            align-items: center !important;
            box-shadow: -10px 10px 30px rgba(0,0,0,0.03) !important;
        }

        /* Right Side (Form Box) */
        div[data-testid="column"]:nth-child(2) {
            background-color: #ffffff !important;
            border-radius: 0 24px 24px 0 !important;
            border: 1px solid #e2e8f0 !important;
            border-left: none !important;
            padding: 3rem 4rem !important;
            box-shadow: 10px 10px 30px rgba(0,0,0,0.03) !important;
        }

        /* RESET the inner columns inside the Form so First/Last name don't break */
        form div[data-testid="column"] {
            background-color: transparent !important;
            border-radius: 0 !important;
            border: none !important;
            padding: 0 !important;
            box-shadow: none !important;
            display: block !important;
        }

        /* ----------------------------------------------------
           IMAGE SIZING & ALIGNMENT (PERFECTLY SET)
           ---------------------------------------------------- */
        [data-testid="stImage"] {
            display: flex;
            justify-content: center;
            align-items: center;
            margin-bottom: 1.5rem;
        }
        [data-testid="stImage"] img {
            max-width: 320px !important; /* Prevents image from stretching out of bounds */
            width: 100% !important;
            height: auto !important;
            object-fit: contain;
            mix-blend-mode: multiply; /* Seamlessly blends image with background */
        }

        /* ----------------------------------------------------
           INPUTS & BUTTONS STYLING
           ---------------------------------------------------- */
        h2 { color: #0f172a !important; font-family: 'Inter', sans-serif; font-weight: 800; margin-bottom: 0.2rem; text-align: center;}
        p { color: #64748b !important; font-size: 0.95rem; text-align: center;}

        /* Input Fields */
        .stTextInput label p {
            color: #334155 !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
            text-align: left !important; /* Keeps labels cleanly aligned left */
        }
        .stTextInput input {
            border-radius: 10px;
            border: 1.5px solid #e2e8f0;
            padding: 12px 16px;
            background-color: #f9fafb;
            color: #0f172a;
            transition: all 0.3s ease;
        }
        .stTextInput input:focus {
            border-color: #4f46e5;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
            background-color: #ffffff;
        }

        /* Primary Button (Bright White Text & Indigo Background) */
        button[kind="primary"] {
            background-color: #4f46e5 !important; /* Indigo */
            border-radius: 10px !important;
            padding: 0.6rem !important;
            border: none !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
        }
        button[kind="primary"] * {
            color: #ffffff !important;
            font-weight: 800 !important;
            font-size: 1.05rem !important;
        }
        button[kind="primary"]:hover { 
            background-color: #4338ca !important; 
            transform: translateY(-2px); 
        }

        /* Secondary Buttons */
        button[kind="secondary"] {
            background-color: #f8fafc !important;
            border-radius: 10px !important;
            padding: 0.6rem !important;
            border: 1px solid #e2e8f0 !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
        }
        button[kind="secondary"] * {
            color: #475569 !important;
            font-weight: 600 !important;
        }
        button[kind="secondary"]:hover {
            background-color: #f1f5f9 !important;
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
                "login_image.jpeg", "login_image.jpg", "login_image.png",
                "Download 3d male character sitting on a sofa and working on a laptop with thinking pose for free.jpeg"
            ])
            if login_img:
                st.image(login_img, use_container_width=True)
            else:
                st.markdown("<div style='font-size: 6rem; text-align:center;'>👨‍💻</div>", unsafe_allow_html=True)
            st.markdown("<h2>Welcome Back!</h2>", unsafe_allow_html=True)
            st.markdown("<p>Pick up right where you left off.</p>", unsafe_allow_html=True)
            
        elif st.session_state.auth_view == "Register":
            register_img = find_image([
                "register_image.jpeg", "register_image.jpg", "register_image.png",
                "Crack the Code to Digital Growth 📈.jpeg"
            ])
            if register_img:
                st.image(register_img, use_container_width=True)
            else:
                st.markdown("<div style='font-size: 6rem; text-align:center;'>🚀</div>", unsafe_allow_html=True)
            st.markdown("<h2>Join Study OS</h2>", unsafe_allow_html=True)
            st.markdown("<p>Crack the code to digital growth.</p>", unsafe_allow_html=True)
            
        elif st.session_state.auth_view == "Reset Password":
            st.markdown("<div style='font-size: 6rem; text-align:center;'>🔐</div>", unsafe_allow_html=True)
            st.markdown("<h2>Secure Account</h2>", unsafe_allow_html=True)
            st.markdown("<p>Let's get you back inside safely.</p>", unsafe_allow_html=True)
        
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
                submit = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                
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
                if st.button("Forgot Password?", use_container_width=True):
                    st.session_state.auth_view = "Reset Password"
                    st.rerun()
            with btn_col2:
                if st.button("Create an account", use_container_width=True):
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
                submit = st.form_submit_button("Register", type="primary", use_container_width=True)
                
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
            
            if st.button("Back to Sign In", use_container_width=True):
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
                submit = st.form_submit_button("Update Password", type="primary", use_container_width=True)
                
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
                            
            if st.button("Back to Sign In", use_container_width=True):
                st.session_state.auth_view = "Sign In"
                st.rerun()

# ==========================================
# --- MAIN APP ROUTER (LOGGED IN) ---
# ==========================================
else:
    # ==========================================
    # --- PURE CSS: PREMIUM 3D ROUND SIDEBAR ---
    # ==========================================
    st.markdown("""
        <style>
        [data-testid="stSidebar"] {
            background-color: #111827 !important; 
            border-right: 1px solid #334155 !important; 
        }
        
        [data-testid="stSidebar"] button {
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.01) 100%) !important;
            backdrop-filter: blur(10px) !important;
            -webkit-backdrop-filter: blur(10px) !important;
            color: #94A3B8 !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-top: 1px solid rgba(255, 255, 255, 0.2) !important;
            border-radius: 50px !important; 
            box-shadow: 0 8px 20px 0 rgba(0, 0, 0, 0.2) !important;
            transition: all 0.3s ease !important;
            font-weight: 600 !important;
            padding: 10px 0 !important;
        }
        [data-testid="stSidebar"] button:hover {
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(239, 68, 68, 0.05) 100%) !important; 
            color: #F8FAFC !important; 
            border-color: rgba(239, 68, 68, 0.5) !important;
            border-top: 1px solid rgba(255, 255, 255, 0.3) !important;
            box-shadow: 0 8px 25px 0 rgba(239, 68, 68, 0.2) !important;
            transform: translateY(-2px);
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. Build the Premium Sidebar
    with st.sidebar:
        
        # ==========================================
        # --- 3D GLASS BRANDING CARD ---
        # ==========================================
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.01) 100%);
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-top: 1px solid rgba(255, 255, 255, 0.2);
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3), inset 0 2px 4px rgba(255, 255, 255, 0.02);
                border-radius: 30px; 
                padding: 20px 15px;
                margin: 5px 10px 25px 10px; 
                text-align: center;
                transition: transform 0.3s ease;
            ">
                <h2 style='color: #F8FAFC; margin: 0 0 5px 0; font-weight: 800; letter-spacing: 0.5px; font-size: 1.6rem; text-shadow: 0 4px 6px rgba(0,0,0,0.5);'>
                    🧠 Study OS
                </h2>
                <div style='height: 1px; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent); margin: 12px 10px;'></div>
                <p style='color: #94A3B8; font-size: 0.9rem; margin: 0; letter-spacing: 0.3px;'>
                    Welcome, <span style='color: #818CF8; font-weight: 700;'>{first_name}</span>
                </p>
            </div>
        """.format(first_name=st.session_state.user_info.get('first_name', 'Student')), unsafe_allow_html=True)
        
        # ==========================================
        # --- PERFECT ROUND PILL NAVIGATION MENU ---
        # ==========================================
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
                    "color": "#94A3B8", 
                    "font-size": "1.2rem"
                }, 
                "nav-link": {
                    "font-size": "0.95rem", 
                    "text-align": "left", 
                    "margin": "8px 15px", 
                    "color": "#CBD5E1", 
                    "border-radius": "50px !important", 
                    "padding": "12px 20px",
                    "background-color": "transparent", 
                    "transition": "all 0.3s ease"
                },
                "nav-link:hover": {
                    "background-color": "rgba(255, 255, 255, 0.05) !important", 
                    "border-radius": "50px !important" 
                },
                "nav-link-selected": {
                    "background-color": "rgba(99, 102, 241, 0.15) !important", 
                    "color": "#818CF8 !important",            
                    "font-weight": "600",
                    "border": "1px solid rgba(99, 102, 241, 0.3) !important",
                    "border-top": "1px solid rgba(255, 255, 255, 0.2) !important", 
                    "border-radius": "50px !important", 
                    "box-shadow": "0 6px 15px rgba(0, 0, 0, 0.2), inset 0 2px 4px rgba(255, 255, 255, 0.05) !important"
                },
            }
        )
        
        st.markdown("<br>", unsafe_allow_html=True) 
        
        # Custom sleek divider
        st.markdown("""
            <hr style="border: none; height: 1px; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent); margin-bottom: 20px; width: 80%; margin-left: auto; margin-right: auto;">
        """, unsafe_allow_html=True)
        
        # --- MODIFIED LOGOUT BUTTON ---
        col1, col2, col3 = st.columns([0.1, 1, 0.1]) 
        with col2:
            if st.button("🚪 Logout", width='stretch'):
                logout_confirmation_popup() 

    # ==========================================
    # --- LAZY LOADING ROUTER ---
    # Only loads the heavy libraries AFTER login, making the website instant!
    # ==========================================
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
