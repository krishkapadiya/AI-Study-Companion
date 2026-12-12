import streamlit as st
import time
from database.users import update_user_profile, delete_user
from src.auth.session import logout_user

# ==========================================
# --- SAFETY POPUP FOR DELETION ---
# ==========================================
@st.dialog("⚠️ Confirm Account Deletion")
def delete_account_popup(email, first_name):
    st.error("This action is permanent and cannot be undone. All your data will be wiped.")
    
    # Personalized confirmation message
    st.markdown(f"**Are you sure you want to delete account {first_name}?**")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Cancel", width="stretch"):
            st.rerun()
    with col2:
        if st.button("Yes, Delete Forever", type="primary", width="stretch"):
            with st.spinner("Erasing data..."):
                # 1. Delete from MongoDB
                success = delete_user(email)
                if success:
                    st.toast("Account deleted successfully.", icon="✅")
                    time.sleep(1.5)
                    # 2. Clear the session and kick them to the login screen
                    logout_user()
                    st.rerun()
                else:
                    st.error("Failed to delete account. Please try again.")

def render():
    # Hide the default form border so everything looks like one unified box
    st.markdown("""
        <style>
        [data-testid="stForm"] {
            border: none !important;
            padding: 0 !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # Get current user data from the active session
    user = st.session_state.user_info
    email = user.get('email', '')
    first_name = user.get('first_name', 'Student')
    
    st.markdown("<h2 style='margin-bottom: 0;'>My Profile 👤</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94A3B8; margin-top: 5px; margin-bottom: 2rem;'>View and manage your personal information.</p>", unsafe_allow_html=True)
    
    # ==========================================
    # --- THE UNIFIED MODERN PROFILE BOX ---
    # ==========================================
    with st.container(border=True):
        
        # --- SECTION 1: EDIT PROFILE ---
        st.markdown("### ✏️ Edit Profile")
        st.markdown("<p style='color:#94A3B8; font-size: 0.9rem;'>Update your details below:</p>", unsafe_allow_html=True)
        
        with st.form("edit_profile_form"):
            edit_c1, edit_c2 = st.columns(2)
            with edit_c1:
                new_first = st.text_input("First Name", value=user.get('first_name', ''))
            with edit_c2:
                new_last = st.text_input("Last Name", value=user.get('last_name', ''))
                
            new_phone = st.text_input("Phone Number", value=user.get('phone', ''))
            
            st.caption(f"🔒 Email address ({email}) cannot be changed directly for security reasons.")
            
            submit = st.form_submit_button("Save Changes", type="primary")
            
            if submit:
                # 1. Clean the inputs (removes invisible spaces from start and end)
                clean_first = new_first.strip()
                clean_last = new_last.strip()
                clean_phone = new_phone.strip()
                
                # 2. Validation Check (Make sure they aren't completely empty after stripping)
                if not clean_first or not clean_last or not clean_phone:
                    st.warning("⚠️ All fields are required.")
                else:
                    # 3. If everything is valid, proceed to save to database
                    with st.spinner("Saving to database..."):
                        success = update_user_profile(email, clean_first, clean_last, clean_phone)
                        
                        if success:
                            st.session_state.user_info['first_name'] = clean_first
                            st.session_state.user_info['last_name'] = clean_last
                            st.session_state.user_info['phone'] = clean_phone
                            
                            st.success("✅ Profile updated successfully!")
                            time.sleep(1)
                            st.rerun() 
                        else:
                            st.error(f"⚠️ Failed to update profile.")
        
        # Custom divider to separate the sections cleanly
        st.markdown("<hr style='margin: 1.5rem 0; border-color: #334155;'>", unsafe_allow_html=True)
        
        # --- SECTION 2: DELETE ACCOUNT (Inline, no red box) ---
        del_col1, del_col2 = st.columns([3, 1])
        with del_col1:
            st.markdown("<p style='margin:0; font-weight: 600; font-size: 1.05rem;'>Delete Account</p>", unsafe_allow_html=True)
            st.markdown("<p style='margin:0; color:#EF4444; font-size: 0.85rem;'>Permanently remove your account and all associated data.</p>", unsafe_allow_html=True)
        with del_col2:
            # Pushes the button down slightly to align with the text
            st.write("") 
            # FIXED: Updated use_container_width to width='stretch'
            if st.button("🗑️ Delete Account", type="primary", width="stretch"):
                delete_account_popup(email, first_name)
