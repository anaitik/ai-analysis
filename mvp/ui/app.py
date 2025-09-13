import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.coordinator import CoordinatorAgent
from memory.business_knowledge import BusinessKnowledgeBase
from memory.conversation_memory import ConversationMemory

# Initialize components (in a real application, these would be shared with the API)
knowledge_base = BusinessKnowledgeBase()
conversation_memory = ConversationMemory()
coordinator = CoordinatorAgent(knowledge_base, conversation_memory)

# Set page config
st.set_page_config(
    page_title="AI CEO Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/150x150.png?text=AI+CEO", width=150)
    st.title("AI CEO Dashboard")
    
    # Business selection (simulated)
    business_type = st.selectbox(
        "Business Type",
        ["Retail Store", "Restaurant", "Manufacturing", "Professional Services"]
    )
    
    st.divider()
    
    # Navigation
    page = st.radio(
        "Navigation",
        ["Dashboard", "Financial Insights", "Inventory", "Customer Analytics", "AI Assistant"]
    )
    
    st.divider()
    
    # Date range (simulated)
    date_range = st.selectbox(
        "Date Range",
        ["Last 7 days", "Last 30 days", "Last Quarter", "Year to Date", "Custom"]
    )
    
    if date_range == "Custom":
        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")

# Main content area
if page == "Dashboard":
    # Dashboard header
    st.title("Business Dashboard")
    st.subheader(f"Overview for your {business_type}")
    
    # KPI cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Revenue (MTD)", 
            value="₹438,500", 
            delta="12.3%",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            label="Profit Margin", 
            value="24.8%", 
            delta="3.1%",
            delta_color="normal"
        )
    
    with col3:
        st.metric(
            label="Avg Order Value", 
            value="₹1,856", 
            delta="-2.4%",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            label="Customer Satisfaction", 
            value="4.7/5", 
            delta="0.3",
            delta_color="normal"
        )
    
    # Tabs for different sections
    tab1, tab2, tab3 = st.tabs(["Sales Trends", "Inventory Status", "AI Insights"])
    
    with tab1:
        # Sales chart
        st.subheader("Sales Performance")
        
        # Generate sample data
        dates = pd.date_range(start='2023-01-01', periods=30, freq='D')
        sales = pd.DataFrame({
            'Date': dates,
            'Revenue': [50000 + i*1000 + (i**2)*10 for i in range(30)],
            'Transactions': [120 + i*2 + (i**2)/10 for i in range(30)]
        })
        
        fig = px.line(
            sales, 
            x='Date', 
            y=['Revenue'], 
            title='Daily Revenue'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Sales by category
        st.subheader("Sales by Category")
        
        categories = ['Apparel', 'Electronics', 'Home Goods', 'Accessories', 'Food']
        values = [148000, 92000, 84500, 56000, 58000]
        
        fig = px.pie(
            values=values,
            names=categories,
            title='Revenue by Category'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Inventory Status
        st.subheader("Inventory Status")
        
        inventory_data = {
            'Category': ['Apparel', 'Electronics', 'Home Goods', 'Accessories', 'Food'],
            'In Stock': [342, 128, 214, 321, 89],
            'Low Stock': [28, 12, 15, 32, 15],
            'Out of Stock': [5, 3, 1, 8, 2]
        }
        
        df = pd.DataFrame(inventory_data)
        df = df.melt(
            id_vars=['Category'],
            value_vars=['In Stock', 'Low Stock', 'Out of Stock'],
            var_name='Status',
            value_name='Count'
        )
        
        fig = px.bar(
            df,
            x='Category',
            y='Count',
            color='Status',
            title='Inventory Status by Category',
            barmode='stack'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Top items to reorder
        st.subheader("Priority Restock Items")
        
        restock_data = {
            'Item': ['Men\'s T-Shirt (L)', 'Wireless Earbuds', 'Kitchen Knife Set', 'Phone Case', 'Premium Coffee'],
            'Current Stock': [5, 3, 2, 4, 6],
            'Reorder Point': [15, 10, 8, 12, 15],
            'Weekly Sales': [12, 8, 3, 10, 14]
        }
        
        df = pd.DataFrame(restock_data)
        df['Days Until Stockout'] = round(df['Current Stock'] / df['Weekly Sales'] * 7)
        
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    
    with tab3:
        # AI Insights
        st.subheader("AI-Generated Business Insights")
        
        with st.container(border=True):
            st.markdown("#### 💡 Revenue Opportunity")
            st.markdown("""
            **Customer segment analysis shows high-value customers prefer shopping on weekends, 
            but your current staffing levels are lowest on Sundays.**
            
            *Recommendation: Increase Sunday staffing by 20% and run a weekend loyalty promotion 
            to capitalize on this trend. Potential revenue impact: +₹45,000/month.*
            """)
        
        st.markdown("")
        
        with st.container(border=True):
            st.markdown("#### ⚠️ Inventory Alert")
            st.markdown("""
            **5 of your top 10 selling products will be out of stock within 7 days 
            based on current sales velocity.**
            
            *Recommendation: Place expedited orders for these items today. 
            Estimated lost sales if stockout occurs: ₹82,000.*
            """)
        
        st.markdown("")
        
        with st.container(border=True):
            st.markdown("#### 📈 Marketing Insight")
            st.markdown("""
            **Your social media campaign for electronics has 3.2x higher conversion rate 
            than other categories.**
            
            *Recommendation: Reallocate 30% of your marketing budget to electronics promotion
            while maintaining these high-performing ads. Projected ROAS improvement: 28%.*
            """)

elif page == "AI Assistant":
    st.title("AI CEO Assistant")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask your AI CEO assistant..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Display assistant response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            
            # Process with the agent (in a real app, this would be async)
            import asyncio
            response = asyncio.run(coordinator.process_message("dashboard_user", prompt))
            
            message_placeholder.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    # This code will only run when the script is executed directly
    pass 