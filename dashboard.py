import streamlit as st
import database
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

def show_dashboard():
    """Display the dashboard page with statistics and analytics."""
    st.title("📊 Dashboard")
    st.markdown("---")
    
    # Get statistics
    total_students = database.get_total_students()
    total_courses = database.get_total_courses()
    total_payments = database.get_total_payments()
    
    # Display metrics in a nice layout
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="👥 Total Students",
            value=total_students,
            delta=None
        )
    
    with col2:
        st.metric(
            label="📚 Total Courses",
            value=total_courses,
            delta=None
        )
    
    with col3:
        st.metric(
            label="💰 Total Payments",
            value=f"${total_payments:,.2f}" if total_payments else "$0.00",
            delta=None
        )
    
    st.markdown("---")
    
    # Charts Section
    col1, col2 = st.columns(2)
    
    # Chart 1: Students per Course
    with col1:
        st.subheader("📊 Students per Course")
        
        students_per_course = database.get_students_per_course()
        
        if students_per_course:
            df_course = pd.DataFrame(
                list(students_per_course.items()),
                columns=['Course', 'Students']
            )
            
            fig = px.bar(
                df_course,
                x='Course',
                y='Students',
                color='Students',
                color_continuous_scale='Viridis',
                title='Student Enrollment by Course'
            )
            fig.update_layout(
                showlegend=False,
                xaxis_tickangle=-45,
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No students enrolled in any course yet.")
    
    # Chart 2: Monthly Payments
    with col2:
        st.subheader("💼 Monthly Payments Revenue")
        
        monthly_payments = database.get_monthly_payments()
        
        if monthly_payments:
            df_payments = pd.DataFrame(monthly_payments)
            df_payments = df_payments.sort_values('month')
            
            fig = px.line(
                df_payments,
                x='month',
                y='total',
                markers=True,
                title='Revenue Over Time'
            )
            fig.update_traces(line=dict(color='#1f77b4', width=3), marker=dict(size=8))
            fig.update_layout(
                xaxis_title='Month',
                yaxis_title='Amount ($)',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No payment data available yet.")
    
    st.markdown("---")
    
    # Recent Students Section
    st.subheader("📚 Recent Students")
    
    recent_students = database.get_recent_students(limit=10)
    
    if recent_students:
        # Convert to dataframe for better display
        df = pd.DataFrame(recent_students)
        
        # Format display columns
        display_df = df[['id', 'name', 'email', 'phone', 'course']].copy()
        display_df.columns = ['ID', 'Name', 'Email', 'Phone', 'Course']
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No students added yet. Go to the Students page to add a student.")
    
    st.markdown("---")
    
    # Payments Summary
    st.subheader("💰 Recent Payments")
    
    payments_data = database.get_payments()
    
    if payments_data:
        # Get top 10 recent payments
        df_payments = pd.DataFrame(payments_data[:10])
        
        display_payments = df_payments[['id', 'name', 'amount', 'date']].copy()
        display_payments.columns = ['ID', 'Student Name', 'Amount ($)', 'Date']
        
        # Format amount column
        display_payments['Amount ($)'] = display_payments['Amount ($)'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(
            display_payments,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No payments recorded yet. Go to the Payments page to record a payment.")
    
    st.markdown("---")
    
    # Additional Statistics
    st.subheader("📈 Additional Analytics")
    
    col1, col2, col3 = st.columns(3)
    
    if recent_students:
        with col1:
            # Average students per course
            students_per_course = database.get_students_per_course()
            if students_per_course:
                avg_students_per_course = total_students / len(students_per_course)
                st.metric("📊 Avg Students/Course", f"{avg_students_per_course:.1f}")
            else:
                st.metric("📊 Avg Students/Course", "0")
    
    if payments_data:
        with col2:
            # Average payment amount
            avg_payment = sum(p['amount'] for p in payments_data) / len(payments_data)
            st.metric("💵 Avg Payment", f"${avg_payment:,.2f}")
        
        with col3:
            # Total number of transactions
            st.metric("📊 Total Transactions", len(payments_data))
    
    # Footer
    st.markdown("---")
    st.caption("✨ Dashboard shows real-time data. Refresh to see latest updates.")

