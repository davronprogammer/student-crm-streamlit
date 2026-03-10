import streamlit as st
import database
import pandas as pd

def show_courses():
    """Display the courses management page."""
    st.title("📚 Courses Management")
    st.markdown("---")
    
    # Create tabs for organization
    tab1, tab2, tab3 = st.tabs(["➕ Add Course", "📋 View Courses", "📊 Enrollment"])
    
    # Tab 1: Add Course Form
    with tab1:
        st.subheader("Add New Course")
        
        with st.form("add_course_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                course_name = st.text_input(
                    "Course Name *",
                    placeholder="e.g., Python Programming"
                )
            
            with col2:
                duration = st.text_input(
                    "Duration *",
                    placeholder="e.g., 8 weeks, 3 months"
                )
            
            submitted = st.form_submit_button("➕ Add Course", use_container_width=True, type="primary")
            
            if submitted:
                # Validation
                errors = []
                
                if not course_name or course_name.strip() == "":
                    errors.append("Course name is required")
                
                if not duration or duration.strip() == "":
                    errors.append("Duration is required")
                
                if errors:
                    for error in errors:
                        st.error(f"❌ {error}")
                else:
                    success, message = database.add_course(course_name, duration)
                    if success:
                        st.success(f"✅ {message}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
    
    # Tab 2: View All Courses
    with tab2:
        st.subheader("All Courses")
        
        courses_data = database.get_courses()
        
        if courses_data:
            # Convert to dataframe
            df = pd.DataFrame(courses_data)
            
            # Display statistics
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("📚 Total Courses", len(courses_data))
            with col_b:
                # Count students enrolled in courses
                students_enrolled = len(set(
                    student['course'] for student in database.get_students()
                    if student['course']
                ))
                st.metric("👥 Courses with Students", students_enrolled)
            
            st.markdown("---")
            
            # Display courses table
            display_df = df[['id', 'course_name', 'duration']].copy()
            display_df.columns = ['ID', 'Course Name', 'Duration']
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No courses added yet. Use the form above to add your first course.")
    
    # Tab 3: Enrollment Analytics
    with tab3:
        st.subheader("📊 Student Enrollment by Course")
        
        students = database.get_students()
        courses_data = database.get_courses()
        
        if students and courses_data:
            df_students = pd.DataFrame(students)
            enrollment = df_students['course'].value_counts()
            
            if not enrollment.empty:
                col_chart, col_stats = st.columns(2)
                
                with col_chart:
                    st.bar_chart(enrollment)
                
                with col_stats:
                    st.write("**Enrollment Summary:**")
                    total_enrolled = enrollment.sum()
                    for course, count in enrollment.items():
                        percentage = (count / total_enrolled) * 100 if total_enrolled > 0 else 0
                        st.write(f"• **{course}**: {count} students ({percentage:.1f}%)")
                
                st.markdown("---")
                
                # Detailed enrollment table
                st.subheader("📋 Detailed Enrollment")
                enrollment_df = pd.DataFrame({
                    'Course': enrollment.index,
                    'Student Count': enrollment.values
                }).reset_index(drop=True)
                
                st.dataframe(
                    enrollment_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No students are enrolled in any courses yet.")
        else:
            st.info("No courses or students available for enrollment analysis.")
    
    # Footer
    st.markdown("---")
    st.caption("💡 Tip: Add courses first, then assign them to students when creating student profiles.")