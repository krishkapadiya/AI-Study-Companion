import streamlit as st
import base64
import time

# --- Helper Function to Load Background Images ---
def set_background(image_path):
    """Encodes a local image and sets it as the full-screen background."""
    try:
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
        
        # Inject CSS to set background and create the glass-morphism form style
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/jpeg;base64,{encoded_string}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            /* Glassmorphism styling for the form container */
            div[data-testid="stForm"] {{
                background-color: rgba(15, 23, 42, 0.75); /* Dark semi-transparent */
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                padding: 2rem;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
                backdrop-filter: blur(8px);
                -webkit-backdrop-filter: blur(8px);
            }}
            /* Make text white for better contrast */
            .stMarkdown h1, .stMarkdown h3, label {{
                color: white !important;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        st.warning(f"Image not found at {image_path}. Please check your assets folder.")

# --- Main Authentication Router ---
def render_auth():
    # Keep track of whether the user wants to login or register
    if 'auth_mode' not in st.session_state:
        st.session_state.auth_mode = 'login'

    # Display the correct page based on the state
    if st.session_state.auth_mode == 'login':
        show_login_page()
    else:
        show_register_page()

# --- Login Page (Chalkboard Background) ---
def show_login_page():
    set_background("assets/login_bg.jpg")
    
    # Use empty columns to perfectly center the form
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown("<br><br><br>", unsafe_allow_html=True) # Push down slightly
        
        with st.form("login_form"):
            st.markdown("### 🎓 Welcome Back")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            # Replicating the checkbox from your drawing!
            remember_me = st.checkbox("Remember me") 
            
            submit = st.form_submit_button("Login 🚀", use_container_width=True)
            
            if submit:
                if username and password:
                    # TODO: Replace with your actual database verification
                    # Example: user = verify_login(username, password)
                    if username == "diya" and password == "password123": # Dummy check
                        st.success("Login successful! Redirecting...")
                        time.sleep(1)
                        st.session_state.user_info = {"id": 1, "first_name": "Diya"}
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Try again.")
                else:
                    st.warning("Please fill in both fields.")
        
        # Toggle button to switch to Register
        if st.button("New here? Create an account", use_container_width=True, type="secondary"):
            st.session_state.auth_mode = 'register'
            st.rerun()

# --- Register Page (Glowing Bulb Background) ---
def show_register_page():
    set_background("assets/register_bg.jpg")
    
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("register_form"):
            st.markdown("### ✨ Ignite Your Learning")
            st.caption("Create your AI Study Companion account today.")
            
            f_name = st.text_input("First Name")
            l_name = st.text_input("Last Name")
            new_username = st.text_input("Choose a Username")
            new_password = st.text_input("Create a Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            
            submit = st.form_submit_button("Register Account", use_container_width=True)
            
            if submit:
                if new_password != confirm_password:
                    st.error("Passwords do not match!")
                elif f_name and new_username and new_password:
                    # TODO: Replace with your database user creation function
                    # Example: create_new_user(f_name, l_name, new_username, new_password)
                    st.success("Account created successfully! You can now log in.")
                    time.sleep(1.5)
                    st.session_state.auth_mode = 'login'
                    st.rerun()
                else:
                    st.warning("Please fill in all required fields.")
        
        # Toggle button to switch back to Login
        if st.button("Already have an account? Log in", use_container_width=True, type="secondary"):
            st.session_state.auth_mode = 'login'
            st.rerun()
