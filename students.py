import streamlit as st
import database
import pandas as pd
import re

# Validation functions
def is_valid_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_valid_phone(phone):
    """Validate phone number format."""
    # Accept various phone formats
    phone_clean = re.sub(r'\D', '', phone)
    return len(phone_clean) >= 10

def show_students():
    """Display the students management page."""
    st.title("👥 Students Management")
    st.markdown("---")
    
    # Create tabs for different sections
    tab1, tab2, tab3 = st.tabs(["➕ Add Student", "🔍 Search Students", "📋 All Students"])
    
    # Tab 1: Add Student Form
    with tab1:
        st.subheader("Add New Student")
        
        # Get available courses for dropdown
        courses_list = database.get_course_names()
        if not courses_list:
            st.warning("⚠️ No courses available. Please add courses first in the Courses page.")
            return
        
        # Create form
        with st.form("add_student_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Student Name *", placeholder="Enter full name")
            
            with col2:
                email = st.text_input("Email Address *", placeholder="student@example.com")
            
            col3, col4 = st.columns(2)
            
            with col3:
                phone = st.text_input("Phone Number *", placeholder="555-1234567")
            
            with col4:
                course = st.selectbox("Course *", courses_list)
            
            submitted = st.form_submit_button("➕ Add Student", use_container_width=True, type="primary")
            
            if submitted:
                # Validation
                errors = []
                
                if not name or name.strip() == "":
                    errors.append("Student name is required")
                
                if not email or email.strip() == "":
                    errors.append("Email address is required")
                elif not is_valid_email(email):
                    errors.append("Invalid email format")
                
                if not phone or phone.strip() == "":
                    errors.append("Phone number is required")
                elif not is_valid_phone(phone):
                    errors.append("Phone number must have at least 10 digits")
                
                if not course:
                    errors.append("Course selection is required")
                
                # Check for duplicates
                if database.check_student_exists(name, email):
                    errors.append("Student with this name and email already exists")
                
                if errors:
                    for error in errors:
                        st.error(f"❌ {error}")
                else:
                    success, message = database.add_student(name, phone, email, course)
                    if success:
                        st.success(f"✅ {message}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
    
    # Tab 2: Search Students
    with tab2:
        st.subheader("🔍 Search Students")
        
        search_term = st.text_input(
            "Search by name, email, or phone",
            placeholder="Enter search term...",
            key="search_input"
        )
        
        if search_term:
            search_results = database.search_students(search_term)
            
            if search_results:
                df = pd.DataFrame(search_results)
                display_df = df[['id', 'name', 'email', 'phone', 'course']].copy()
                display_df.columns = ['ID', 'Name', 'Email', 'Phone', 'Course']
                
                st.success(f"Found {len(search_results)} student(s)")
                st.dataframe(display_df, use_container_width=True, hide_index=True)
                
                # Select student to edit
                st.markdown("---")
                st.subheader("✏️ Edit or Delete Selected Student")
                
                student_options = {
                    f"{student['id']} - {student['name']} ({student['email']})": student['id']
                    for student in search_results
                }
                
                selected_student_key = st.selectbox(
                    "Select a student",
                    student_options.keys(),
                    key="search_select"
                )
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("✏️ Edit", use_container_width=True, key="edit_search"):
                        st.session_state.edit_student_id = student_options[selected_student_key]
                        st.session_state.show_edit_form = True
                
                with col2:
                    if st.button("🗑️ Delete", use_container_width=True, key="delete_search"):
                        student_id = student_options[selected_student_key]
                        success, message = database.delete_student(student_id)
                        if success:
                            st.success(f"✅ {message}")
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
                
                with col3:
                    st.empty()  # Placeholder for spacing
            else:
                st.info("No students found matching your search.")
        else:
            st.info("Enter a search term to find students.")
    
    # Tab 3: All Students
    with tab3:
        st.subheader("📋 All Students")
        
        # Get all students
        students_data = database.get_students()
        
        if students_data:
            # Convert to dataframe
            df = pd.DataFrame(students_data)
            
            # Display statistics
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("📊 Total Students", len(students_data))
            with col_b:
                # Count students by course
                course_counts = df['course'].value_counts()
                st.metric("📚 Courses Offered", len(course_counts))
            
            st.markdown("---")
            
            # Display students table
            display_df = df[['id', 'name', 'email', 'phone', 'course']].copy()
            display_df.columns = ['ID', 'Name', 'Email', 'Phone', 'Course']
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown("---")
            
            # Action section
            st.subheader("⚙️ Actions")
            col1, col2 = st.columns(2)
            
            student_options = {
                f"{student['id']} - {student['name']}": student['id']
                for student in students_data
            }
            
            selected_student_key = st.selectbox(
                "Select a student to manage",
                student_options.keys()
            )
            
            with col1:
                if st.button("✏️ Edit Student", use_container_width=True, key="edit_btn"):
                    st.session_state.edit_student_id = student_options[selected_student_key]
                    st.session_state.show_edit_form = True
            
            with col2:
                if st.button("🗑️ Delete Student", use_container_width=True, key="delete_btn", type="secondary"):
                    student_id = student_options[selected_student_key]
                    success, message = database.delete_student(student_id)
                    if success:
                        st.success(f"✅ {message}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
        else:
            st.info("No students added yet. Use the form above to add your first student!")
    
    # Edit Form (displayed as a modal)
    if 'show_edit_form' in st.session_state and st.session_state.show_edit_form:
        st.markdown("---")
        st.subheader("✏️ Edit Student Information")
        
        student_id = st.session_state.edit_student_id
        student = database.get_student_by_id(student_id)
        
        if student:
            courses_list = database.get_course_names()
            
            with st.form("edit_student_form"):
                name = st.text_input("Student Name *", value=student['name'])
                email = st.text_input("Email Address *", value=student['email'])
                phone = st.text_input("Phone Number *", value=student['phone'])
                course = st.selectbox("Course *", courses_list, index=courses_list.index(student['course']) if student['course'] in courses_list else 0)
                
                col1, col2 = st.columns(2)
                with col1:
                    submitted = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                with col2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        st.session_state.show_edit_form = False
                        st.rerun()
                
                if submitted:
                    # Validation
                    errors = []
                    
                    if not name or name.strip() == "":
                        errors.append("Student name is required")
                    
                    if not email or email.strip() == "":
                        errors.append("Email address is required")
                    elif not is_valid_email(email):
                        errors.append("Invalid email format")
                    
                    if not phone or phone.strip() == "":
                        errors.append("Phone number is required")
                    elif not is_valid_phone(phone):
                        errors.append("Phone number must have at least 10 digits")
                    
                    if not course:
                        errors.append("Course selection is required")
                    
                    if errors:
                        for error in errors:
                            st.error(f"❌ {error}")
                    else:
                        success, message = database.update_student(student_id, name, phone, email, course)
                        if success:
                            st.success(f"✅ {message}")
                            st.session_state.show_edit_form = False
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")

