import streamlit as st
import database
import dashboard
import students
import courses
import payments

# Configure page
st.set_page_config(
    page_title="Student CRM",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
database.init_database()

# Custom CSS for better styling
st.markdown("""
    <style>
    .login-container {
        max-width: 400px;
        margin: 50px auto;
        padding: 30px;
        border-radius: 10px;
        background-color: #f0f2f6;
    }
    .main-header {
        color: #1f77b4;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-card {
        padding: 20px;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None

# Login page
def show_login():
    """Display the login page."""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        st.title("🔐 Student CRM Login")
        st.markdown("---")
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        if st.button("Login", key="login_btn", use_container_width=True):
            if database.verify_admin(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful! 🎉")
                st.rerun()
            else:
                st.error("Invalid username or password!")
        
        st.markdown("---")
        st.caption("💡 Default credentials: username=admin, password=admin123")
        st.markdown("</div>", unsafe_allow_html=True)

# Main app
def show_main_app():
    """Display the main application."""
    # Sidebar Navigation
    st.sidebar.title("📚 Student CRM")
    st.sidebar.markdown(f"👤 Logged in as: **{st.session_state.username}**")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Navigation",
        ["Dashboard", "Students", "Courses", "Payments"]
    )
    
    st.sidebar.markdown("---")
    
    # Logout button
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.rerun()
    
    st.sidebar.info("Student CRM Application\nManage your students, courses, and payments efficiently.")
    
    # Route to appropriate page
    if page == "Dashboard":
        dashboard.show_dashboard()
    elif page == "Students":
        students.show_students()
    elif page == "Courses":
        courses.show_courses()
    elif page == "Payments":
        payments.show_payments()

# Main logic
if not st.session_state.logged_in:
    show_login()
else:
    show_main_app()
