import logging
import json
import base64
import io
import random
from datetime import datetime
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

logger = logging.getLogger(__name__)

# In a real implementation, this would use a cloud storage service
# For the MVP, we'll simulate by returning base64 encoded images or URLs

async def generate_visualization(description: str, user_id: str) -> str:
    """
    Generate a visualization based on the description.
    Returns a URL to the generated visualization.
    
    In a real implementation, this would generate and upload to cloud storage.
    For the MVP, we'll return a base64 data URL or a placeholder URL.
    """
    try:
        logger.info(f"Generating visualization for user {user_id}: {description}")
        
        # Parse the description to determine what to generate
        viz_type = None
        data_type = None
        
        # Look for key indicators in the description
        if "trend" in description.lower() or "over time" in description.lower():
            viz_type = "trend"
        elif "comparison" in description.lower() or "breakdown" in description.lower():
            viz_type = "comparison"
        elif "distribution" in description.lower():
            viz_type = "distribution"
        elif "forecast" in description.lower() or "prediction" in description.lower():
            viz_type = "forecast"
        else:
            # Default to trend
            viz_type = "trend"
        
        # Look for data types
        if "revenue" in description.lower() or "sales" in description.lower():
            data_type = "revenue"
        elif "profit" in description.lower():
            data_type = "profit"
        elif "customer" in description.lower():
            data_type = "customers"
        elif "inventory" in description.lower() or "stock" in description.lower():
            data_type = "inventory"
        elif "order" in description.lower():
            data_type = "orders"
        else:
            # Default to revenue
            data_type = "revenue"
        
        # Generate the appropriate visualization
        if viz_type == "trend":
            img_data = generate_trend_chart(data_type, description)
        elif viz_type == "comparison":
            img_data = generate_comparison_chart(data_type, description)
        elif viz_type == "distribution":
            img_data = generate_distribution_chart(data_type, description)
        elif viz_type == "forecast":
            img_data = generate_forecast_chart(data_type, description)
        else:
            # Fallback
            img_data = generate_trend_chart(data_type, description)
        
        # In a real implementation, this would upload to cloud storage and return URL
        # For the MVP, return the base64 data URL
        return img_data
    
    except Exception as e:
        logger.error(f"Error generating visualization: {e}")
        # Return a placeholder error image
        return "https://via.placeholder.com/500x300?text=Visualization+Error"

def generate_trend_chart(data_type: str, description: str) -> str:
    """Generate a trend chart using Plotly"""
    # Create synthetic data for the trend
    months = 12
    dates = [(datetime.now().replace(day=1) - pd.DateOffset(months=months-i-1)).strftime("%Y-%m") 
             for i in range(months)]
    
    # Base values vary by data type
    if data_type == "revenue":
        base_value = 300000
        title = "Monthly Revenue"
        y_label = "Revenue (₹)"
    elif data_type == "profit":
        base_value = 90000
        title = "Monthly Profit"
        y_label = "Profit (₹)"
    elif data_type == "customers":
        base_value = 500
        title = "Monthly New Customers"
        y_label = "New Customers"
    elif data_type == "inventory":
        base_value = 1000
        title = "Inventory Levels"
        y_label = "Units in Stock"
    else:
        base_value = 800
        title = "Monthly Orders"
        y_label = "Order Count"
    
    # Generate trend data with seasonality and growth
    values = []
    for i, month in enumerate(dates):
        month_dt = datetime.strptime(month, "%Y-%m")
        month_num = month_dt.month
        
        # Growth trend (2% monthly growth)
        trend_factor = 1.02 ** i
        
        # Seasonality
        seasonal_factors = {
            1: 0.85,  # January
            2: 0.9,   # February
            3: 0.95,  # March
            4: 1.0,   # April
            5: 1.05,  # May
            6: 1.1,   # June
            7: 1.0,   # July
            8: 1.05,  # August
            9: 1.1,   # September
            10: 1.15, # October
            11: 1.2,  # November
            12: 1.3   # December
        }
        seasonal_factor = seasonal_factors[month_num]
        
        # Random noise (±10%)
        noise = random.uniform(0.9, 1.1)
        
        # Calculate value
        value = base_value * trend_factor * seasonal_factor * noise
        values.append(round(value, 2))
    
    # Create DataFrame
    df = pd.DataFrame({
        'date': dates,
        'value': values
    })
    
    # Create Plotly figure
    fig = px.line(df, x='date', y='value', title=title)
    fig.update_layout(
        xaxis_title="Month",
        yaxis_title=y_label,
        template="plotly_white"
    )
    
    # Customize Y-axis format
    if data_type in ["revenue", "profit"]:
        fig.update_layout(yaxis_tickprefix="₹")
    
    # In a real implementation, save to file & upload to cloud storage
    # For the MVP, return a temporary URL or data URL
    img_bytes = fig.to_image(format="png", width=800, height=450)
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return f"data:image/png;base64,{img_base64}"

def generate_comparison_chart(data_type: str, description: str) -> str:
    """Generate a comparison chart using Plotly"""
    # Determine the comparison dimension from the description
    dimension = "category"  # Default
    
    if "region" in description.lower() or "location" in description.lower():
        dimension = "region"
        categories = ["North", "South", "East", "West", "Central"]
    elif "customer" in description.lower() or "segment" in description.lower():
        dimension = "segment"
        categories = ["VIP", "Regular", "Occasional", "New", "Inactive"]
    elif "channel" in description.lower():
        dimension = "channel"
        categories = ["Website", "Mobile App", "In-store", "Marketplace", "Partner"]
    else:
        dimension = "category"
        categories = ["Electronics", "Apparel", "Home Goods", "Accessories", "Food"]
    
    # Base values vary by data type
    if data_type == "revenue":
        base_value = 300000 / len(categories)
        title = f"Revenue by {dimension.capitalize()}"
        y_label = "Revenue (₹)"
    elif data_type == "profit":
        base_value = 90000 / len(categories)
        title = f"Profit by {dimension.capitalize()}"
        y_label = "Profit (₹)"
    elif data_type == "customers":
        base_value = 500 / len(categories)
        title = f"Customers by {dimension.capitalize()}"
        y_label = "Customer Count"
    elif data_type == "inventory":
        base_value = 1000 / len(categories)
        title = f"Inventory by {dimension.capitalize()}"
        y_label = "Units in Stock"
    else:
        base_value = 800 / len(categories)
        title = f"Orders by {dimension.capitalize()}"
        y_label = "Order Count"
    
    # Generate comparison data
    values = []
    for category in categories:
        # Apply category-specific factors
        if dimension == "category":
            if category == "Electronics":
                factor = 2.0
            elif category == "Food":
                factor = 0.5
            else:
                factor = random.uniform(0.8, 1.2)
        elif dimension == "segment":
            if category == "VIP":
                factor = 2.2
            elif category == "Inactive":
                factor = 0.3
            else:
                factor = random.uniform(0.8, 1.2)
        else:
            factor = random.uniform(0.8, 1.2)
        
        value = base_value * factor
        values.append(round(value, 2))
    
    # Create DataFrame
    df = pd.DataFrame({
        'category': categories,
        'value': values
    })
    
    # Create Plotly figure
    fig = px.bar(df, x='category', y='value', title=title)
    fig.update_layout(
        xaxis_title=dimension.capitalize(),
        yaxis_title=y_label,
        template="plotly_white"
    )
    
    # Customize Y-axis format
    if data_type in ["revenue", "profit"]:
        fig.update_layout(yaxis_tickprefix="₹")
    
    # Format as data URL
    img_bytes = fig.to_image(format="png", width=800, height=450)
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return f"data:image/png;base64,{img_base64}"

def generate_distribution_chart(data_type: str, description: str) -> str:
    """Generate a distribution chart using Plotly"""
    # Generate synthetic distribution data
    n_points = 100
    
    # Base values and titles vary by data type
    if data_type == "revenue":
        mean = 30000
        std = 10000
        title = "Revenue Distribution"
        x_label = "Revenue (₹)"
    elif data_type == "profit":
        mean = 9000
        std = 3000
        title = "Profit Distribution"
        x_label = "Profit (₹)"
    elif data_type == "customers":
        mean = 50
        std = 15
        title = "Customer Distribution"
        x_label = "Number of Customers"
    elif data_type == "inventory":
        mean = 100
        std = 30
        title = "Inventory Distribution"
        x_label = "Inventory Level"
    else:
        mean = 80
        std = 20
        title = "Order Distribution"
        x_label = "Order Size"
    
    # Generate normally distributed data
    data = np.random.normal(mean, std, n_points)
    
    # Create histogram
    fig = px.histogram(data, title=title)
    fig.update_layout(
        xaxis_title=x_label,
        yaxis_title="Frequency",
        template="plotly_white"
    )
    
    # Format as data URL
    img_bytes = fig.to_image(format="png", width=800, height=450)
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return f"data:image/png;base64,{img_base64}"

def generate_forecast_chart(data_type: str, description: str) -> str:
    """Generate a forecast chart using Plotly"""
    # Generate historical + forecast data
    historical_months = 12
    forecast_months = 6
    total_months = historical_months + forecast_months
    
    # Generate dates for the entire period
    dates = [(datetime.now().replace(day=1) - pd.DateOffset(months=historical_months-i-1)) 
             for i in range(total_months)]
    
    # Convert dates to string format
    date_strings = [d.strftime("%Y-%m") for d in dates]
    
    # Base values vary by data type
    if data_type == "revenue":
        base_value = 300000
        title = "Revenue Forecast"
        y_label = "Revenue (₹)"
    elif data_type == "profit":
        base_value = 90000
        title = "Profit Forecast"
        y_label = "Profit (₹)"
    elif data_type == "customers":
        base_value = 500
        title = "Customer Forecast"
        y_label = "Number of Customers"
    elif data_type == "inventory":
        base_value = 1000
        title = "Inventory Forecast"
        y_label = "Inventory Level"
    else:
        base_value = 800
        title = "Order Forecast"
        y_label = "Number of Orders"
    
    # Generate values with trend, seasonality and noise
    values = []
    for i in range(total_months):
        month_num = dates[i].month
        
        # Growth trend (2% monthly growth)
        trend_factor = 1.02 ** i
        
        # Seasonality
        seasonal_factors = {
            1: 0.85, 2: 0.9, 3: 0.95, 4: 1.0, 
            5: 1.05, 6: 1.1, 7: 1.0, 8: 1.05,
            9: 1.1, 10: 1.15, 11: 1.2, 12: 1.3
        }
        seasonal_factor = seasonal_factors[month_num]
        
        # More noise in historical, less in forecast
        if i < historical_months:
            noise = random.uniform(0.9, 1.1)
        else:
            noise = random.uniform(0.95, 1.05)  # Less noise in forecast
        
        # Calculate value
        value = base_value * trend_factor * seasonal_factor * noise
        values.append(round(value, 2))
    
    # Split into historical and forecast
    historical_dates = date_strings[:historical_months]
    forecast_dates = date_strings[historical_months:]
    
    historical_values = values[:historical_months]
    forecast_values = values[historical_months:]
    
    # Create DataFrame
    df_hist = pd.DataFrame({
        'date': historical_dates,
        'value': historical_values,
        'type': 'Historical'
    })
    
    df_forecast = pd.DataFrame({
        'date': forecast_dates,
        'value': forecast_values,
        'type': 'Forecast'
    })
    
    df = pd.concat([df_hist, df_forecast])
    
    # Create Plotly figure
    fig = px.line(df, x='date', y='value', color='type', 
                  title=title, 
                  color_discrete_map={'Historical': 'blue', 'Forecast': 'red'})
    
    fig.update_layout(
        xaxis_title="Month",
        yaxis_title=y_label,
        template="plotly_white"
    )
    
    # Add shaded confidence interval for forecast
    x_forecast = forecast_dates
    y_forecast = forecast_values
    y_lower = [v * 0.9 for v in y_forecast]  # Lower bound: 90% of forecast
    y_upper = [v * 1.1 for v in y_forecast]  # Upper bound: 110% of forecast
    
    fig.add_trace(go.Scatter(
        x=x_forecast + x_forecast[::-1],
        y=y_upper + y_lower[::-1],
        fill='toself',
        fillcolor='rgba(255,0,0,0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        showlegend=False,
        name='Confidence Interval'
    ))
    
    # Format as data URL
    img_bytes = fig.to_image(format="png", width=800, height=450)
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    
    return f"data:image/png;base64,{img_base64}" 