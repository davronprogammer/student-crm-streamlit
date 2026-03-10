import streamlit as st
import database
import pandas as pd
import plotly.express as px
from datetime import datetime

def show_payments():
    """Display the payments management page."""
    st.title("💰 Payments Management")
    st.markdown("---")
    
    # Create tabs for organization
    tab1, tab2, tab3 = st.tabs(["💵 Record Payment", "📋 View Payments", "📊 Analytics"])
    
    # Tab 1: Record Payment Form
    with tab1:
        st.subheader("Record New Payment")
        
        # Get all students
        students_list = database.get_students()
        
        if students_list:
            # Create student options for selectbox
            student_options = {
                f"{student['name']} (ID: {student['id']})": student['id']
                for student in students_list
            }
            
            # Create form
            with st.form("add_payment_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    selected_student = st.selectbox(
                        "Select Student *",
                        student_options.keys()
                    )
                
                with col2:
                    amount = st.number_input(
                        "Payment Amount ($) *",
                        min_value=0.01,
                        step=0.01,
                        format="%.2f"
                    )
                
                payment_date = st.date_input(
                    "Payment Date *",
                    value=datetime.now()
                )
                
                notes = st.text_area(
                    "Payment Notes (Optional)",
                    placeholder="Add any notes about this payment..."
                )
                
                submitted = st.form_submit_button("💰 Record Payment", use_container_width=True, type="primary")
                
                if submitted:
                    # Validation
                    errors = []
                    
                    if not selected_student:
                        errors.append("Student selection is required")
                    
                    if amount <= 0:
                        errors.append("Payment amount must be greater than zero")
                    
                    if not payment_date:
                        errors.append("Payment date is required")
                    
                    if errors:
                        for error in errors:
                            st.error(f"❌ {error}")
                    else:
                        student_id = student_options[selected_student]
                        payment_date_str = payment_date.strftime("%Y-%m-%d")
                        
                        success, message = database.add_payment(
                            student_id,
                            amount,
                            payment_date_str
                        )
                        
                        if success:
                            st.success(f"✅ {message}")
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
        else:
            st.warning("⚠️ No students available. Please add students first in the Students page.")
    
    # Tab 2: View All Payments
    with tab2:
        st.subheader("All Payments")
        
        # Get all payments
        payments_data = database.get_payments()
        
        if payments_data:
            # Convert to dataframe
            df = pd.DataFrame(payments_data)
            
            # Display statistics
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                st.metric("📊 Total Payments", len(payments_data))
            
            with col_b:
                total_amount = df['amount'].sum()
                st.metric("💵 Total Amount", f"${total_amount:,.2f}")
            
            with col_c:
                avg_amount = df['amount'].mean()
                st.metric("📈 Average Payment", f"${avg_amount:,.2f}")
            
            st.markdown("---")
            
            # Filter and search options
            col1, col2 = st.columns(2)
            
            with col1:
                # Search by student name
                search_student = st.text_input(
                    "Filter by student name",
                    placeholder="Start typing a student name..."
                )
            
            with col2:
                # Filter by date range
                min_date = pd.to_datetime(df['date']).min().date()
                max_date = pd.to_datetime(df['date']).max().date()
                
                # Handle case where min_date equals max_date
                if min_date < max_date:
                    date_range = st.slider(
                        "Filter by date range",
                        value=(min_date, max_date),
                        min_value=min_date,
                        max_value=max_date
                    )
                else:
                    st.info("📅 Only one payment date available")
                    date_range = (min_date, max_date)
            
            # Apply filters
            filtered_df = df.copy()
            
            if search_student:
                filtered_df = filtered_df[filtered_df['name'].str.contains(search_student, case=False, na=False)]
            
            filtered_df['date_only'] = pd.to_datetime(filtered_df['date']).dt.date
            filtered_df = filtered_df[
                (filtered_df['date_only'] >= date_range[0]) &
                (filtered_df['date_only'] <= date_range[1])
            ]
            
            st.markdown("---")
            
            # Display payments table
            display_df = filtered_df[['id', 'name', 'amount', 'date']].copy()
            display_df.columns = ['ID', 'Student Name', 'Amount ($)', 'Date']
            
            # Format amount column
            display_df['Amount ($)'] = display_df['Amount ($)'].apply(lambda x: f"${x:,.2f}")
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )
            
            if len(filtered_df) == 0:
                st.info("No payments found matching your filters.")
        else:
            st.info("No payments recorded yet. Use the form above to record your first payment!")
    
    # Tab 3: Analytics
    with tab3:
        st.subheader("📊 Payment Analytics")
        
        payments_data = database.get_payments()
        
        if payments_data:
            df = pd.DataFrame(payments_data)
            
            # Top Students by Payment
            st.subheader("💎 Top Students by Total Payments")
            
            student_totals = {}
            for payment in payments_data:
                student_name = payment['name']
                if student_name not in student_totals:
                    student_totals[student_name] = 0
                student_totals[student_name] += payment['amount']
            
            # Sort and get top 10
            top_students = sorted(
                student_totals.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]
            
            if top_students:
                col_chart, col_table = st.columns(2)
                
                with col_chart:
                    top_df = pd.DataFrame(top_students, columns=['Student', 'Total Amount'])
                    fig = px.bar(
                        top_df,
                        x='Total Amount',
                        y='Student',
                        orientation='h',
                        color='Total Amount',
                        color_continuous_scale='Viridis'
                    )
                    fig.update_layout(
                        showlegend=False,
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col_table:
                    st.write("**Payment Summary:**")
                    for name, total in top_students:
                        st.write(f"• **{name}**: ${total:,.2f}")
            
            st.markdown("---")
            
            # Payment Distribution
            st.subheader("📈 Payment Distribution")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Payment frequency by amount range
                st.write("**Payment Amount Distribution:**")
                
                # Create bins for payment amounts
                bins = [0, 100, 500, 1000, float('inf')]
                labels = ['$0-$100', '$100-$500', '$500-$1000', '$1000+']
                df['amount_range'] = pd.cut(df['amount'], bins=bins, labels=labels)
                
                amount_distribution = df['amount_range'].value_counts()
                
                fig = px.pie(
                    values=amount_distribution.values,
                    names=amount_distribution.index,
                    title='Payment Amount Distribution'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Recent payment trend
                st.write("**Payment Trend (Last 12 Months):**")
                
                df['month'] = pd.to_datetime(df['date']).dt.to_period('M')
                monthly_trend = df.groupby('month')['amount'].sum()
                
                fig = px.line(
                    x=monthly_trend.index.astype(str),
                    y=monthly_trend.values,
                    markers=True,
                    title='Monthly Payment Trend'
                )
                fig.update_traces(line=dict(color='#1f77b4', width=2), marker=dict(size=8))
                fig.update_layout(
                    xaxis_title='Month',
                    yaxis_title='Amount ($)',
                    height=400,
                    hovermode='x unified',
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No payment data available yet. Record your first payment to see analytics.")
