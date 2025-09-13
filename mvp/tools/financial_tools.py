import logging
import json
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from langchain.tools import tool

logger = logging.getLogger(__name__)

# In a real implementation, these tools would connect to actual data sources
# For the MVP, we'll simulate the data

def get_cashflow_tool():
    @tool("get_cashflow")
    def get_cashflow(period: str = "last_30_days") -> str:
        """
        Get cash flow information for the specified period.
        Valid periods: last_7_days, last_30_days, last_quarter, year_to_date
        Returns cash inflows, outflows, and net cash flow.
        """
        # In a real implementation, this would query financial data
        # For the MVP, we'll generate random but realistic data
        
        if period == "last_7_days":
            days = 7
        elif period == "last_30_days":
            days = 30
        elif period == "last_quarter":
            days = 90
        elif period == "year_to_date":
            days = (datetime.now() - datetime(datetime.now().year, 1, 1)).days
        else:
            days = 30  # Default to 30 days
        
        # Generate daily cash flow data
        dates = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days)]
        inflows = [round(random.uniform(5000, 15000), 2) for _ in range(days)]
        outflows = [round(random.uniform(4000, 12000), 2) for _ in range(days)]
        
        # Calculate totals
        total_inflow = sum(inflows)
        total_outflow = sum(outflows)
        net_cash_flow = total_inflow - total_outflow
        
        # Create a DataFrame for analysis
        df = pd.DataFrame({
            'date': dates,
            'inflow': inflows,
            'outflow': outflows
        })
        df['net'] = df['inflow'] - df['outflow']
        
        # Weekly aggregation
        weekly_data = df.copy()
        weekly_data['week'] = pd.to_datetime(weekly_data['date']).dt.strftime('%Y-W%W')
        weekly_summary = weekly_data.groupby('week').agg({
            'inflow': 'sum',
            'outflow': 'sum',
            'net': 'sum'
        }).reset_index()
        
        # Trend analysis
        recent_trend = "positive" if df['net'].iloc[:7].mean() > 0 else "negative"
        
        # Format the response
        result = {
            "period": period,
            "total_inflow": round(total_inflow, 2),
            "total_outflow": round(total_outflow, 2),
            "net_cash_flow": round(net_cash_flow, 2),
            "current_trend": recent_trend,
            "weekly_summary": weekly_summary[['week', 'inflow', 'outflow', 'net']].to_dict('records')
        }
        
        return json.dumps(result, indent=2)
    
    return get_cashflow

def get_profit_loss_tool():
    @tool("get_profit_loss")
    def get_profit_loss(period: str = "last_30_days") -> str:
        """
        Get profit and loss information for the specified period.
        Valid periods: last_30_days, last_quarter, year_to_date
        Returns revenue, expenses, and profit details.
        """
        # In a real implementation, this would query financial data
        # For the MVP, we'll generate random but realistic data
        
        # Define period length
        if period == "last_30_days":
            days = 30
        elif period == "last_quarter":
            days = 90
        elif period == "year_to_date":
            days = (datetime.now() - datetime(datetime.now().year, 1, 1)).days
        else:
            days = 30  # Default to 30 days
        
        # Generate revenue data
        revenue = round(random.uniform(200000, 500000), 2)
        
        # Generate expense categories
        expenses = {
            "Cost of Goods Sold": round(revenue * random.uniform(0.4, 0.6), 2),
            "Salaries": round(revenue * random.uniform(0.15, 0.25), 2),
            "Rent": round(revenue * random.uniform(0.05, 0.1), 2),
            "Utilities": round(revenue * random.uniform(0.03, 0.05), 2),
            "Marketing": round(revenue * random.uniform(0.05, 0.08), 2),
            "Insurance": round(revenue * random.uniform(0.01, 0.02), 2),
            "Miscellaneous": round(revenue * random.uniform(0.02, 0.04), 2)
        }
        
        total_expenses = sum(expenses.values())
        gross_profit = revenue - expenses["Cost of Goods Sold"]
        net_profit = revenue - total_expenses
        
        # Calculate profit margin
        profit_margin = (net_profit / revenue) * 100
        
        # Format the response
        result = {
            "period": period,
            "revenue": round(revenue, 2),
            "gross_profit": round(gross_profit, 2),
            "total_expenses": round(total_expenses, 2),
            "net_profit": round(net_profit, 2),
            "profit_margin": round(profit_margin, 2),
            "expense_breakdown": {k: round(v, 2) for k, v in expenses.items()}
        }
        
        return json.dumps(result, indent=2)
    
    return get_profit_loss

def get_invoice_status_tool():
    @tool("get_invoice_status")
    def get_invoice_status(status: str = "all") -> str:
        """
        Get status of invoices.
        Valid status filters: all, paid, unpaid, overdue
        Returns invoice details including amount, due date, and days outstanding.
        """
        # In a real implementation, this would query invoice data
        # For the MVP, we'll generate random but realistic data
        
        # Generate random invoices
        num_invoices = random.randint(10, 25)
        
        statuses = ["paid", "unpaid", "overdue"]
        status_weights = [0.6, 0.3, 0.1]  # 60% paid, 30% unpaid, 10% overdue
        
        invoices = []
        for i in range(num_invoices):
            invoice_status = random.choices(statuses, status_weights)[0]
            amount = round(random.uniform(1000, 20000), 2)
            
            # Generate reasonable dates
            if invoice_status == "paid":
                due_date = (datetime.now() - timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d")
                days_outstanding = 0
            elif invoice_status == "unpaid":
                due_date = (datetime.now() + timedelta(days=random.randint(1, 15))).strftime("%Y-%m-%d")
                days_outstanding = (datetime.strptime(due_date, "%Y-%m-%d") - datetime.now()).days
            else:  # overdue
                due_date = (datetime.now() - timedelta(days=random.randint(1, 45))).strftime("%Y-%m-%d")
                days_outstanding = (datetime.now() - datetime.strptime(due_date, "%Y-%m-%d")).days
            
            customer = f"Customer {random.randint(1, 20)}"
            
            invoices.append({
                "invoice_id": f"INV-{2023}{random.randint(1000, 9999)}",
                "customer": customer,
                "amount": amount,
                "status": invoice_status,
                "due_date": due_date,
                "days_outstanding": max(0, days_outstanding)
            })
        
        # Filter by status if requested
        if status != "all":
            invoices = [inv for inv in invoices if inv["status"] == status]
        
        # Calculate summary statistics
        total_amount = sum(inv["amount"] for inv in invoices)
        
        status_summary = {}
        for s in statuses:
            status_invoices = [inv for inv in invoices if inv["status"] == s]
            status_amount = sum(inv["amount"] for inv in status_invoices)
            status_summary[s] = {
                "count": len(status_invoices),
                "amount": round(status_amount, 2)
            }
        
        # Format the response
        result = {
            "total_invoices": len(invoices),
            "total_amount": round(total_amount, 2),
            "status_summary": status_summary,
            "invoices": [
                {k: (round(v, 2) if k == "amount" else v) for k, v in inv.items()}
                for inv in invoices
            ]
        }
        
        return json.dumps(result, indent=2)
    
    return get_invoice_status

def forecast_revenue_tool():
    @tool("forecast_revenue")
    def forecast_revenue(months_ahead: int = 3) -> str:
        """
        Forecast revenue for the specified number of months ahead.
        Valid months_ahead values: 1-12
        Returns monthly revenue projections and growth rates.
        """
        # In a real implementation, this would use historical data and ML models
        # For the MVP, we'll generate a simple trend-based forecast
        
        # Validate input
        months_ahead = max(1, min(int(months_ahead), 12))
        
        # Generate historical data (last 6 months) to base forecast on
        historical_months = 6
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        historical_data = []
        base_revenue = random.uniform(80000, 200000)
        
        # Generate historical data with some randomness and seasonality
        for i in range(historical_months, 0, -1):
            month_num = (current_month - i) % 12 + 1
            year = current_year if month_num <= current_month else current_year - 1
            
            # Add some seasonality - higher in December, lower in January
            seasonal_factor = 1.2 if month_num == 12 else 0.85 if month_num == 1 else 1.0
            
            # Add some trend - growing slowly
            trend_factor = 1 + (0.01 * (historical_months - i))
            
            # Add some randomness
            random_factor = random.uniform(0.95, 1.05)
            
            revenue = base_revenue * seasonal_factor * trend_factor * random_factor
            
            month_name = datetime(year, month_num, 1).strftime("%B %Y")
            historical_data.append({
                "month": month_name,
                "revenue": round(revenue, 2)
            })
        
        # Generate forecast data
        forecast_data = []
        
        for i in range(1, months_ahead + 1):
            month_num = (current_month + i) % 12 + 1
            year = current_year if month_num > current_month else current_year + 1
            
            # Add seasonality
            seasonal_factor = 1.2 if month_num == 12 else 0.85 if month_num == 1 else 1.0
            
            # Add trend - continue growing slowly
            trend_factor = 1 + (0.01 * (historical_months + i))
            
            # Add some randomness but less than historical (it's a forecast)
            random_factor = random.uniform(0.98, 1.02)
            
            revenue = base_revenue * seasonal_factor * trend_factor * random_factor
            
            month_name = datetime(year, month_num, 1).strftime("%B %Y")
            forecast_data.append({
                "month": month_name,
                "revenue": round(revenue, 2)
            })
        
        # Calculate growth rates
        for i in range(len(forecast_data)):
            if i == 0:
                # First forecast month compared to current month
                prev_revenue = historical_data[-1]["revenue"]
            else:
                # Subsequent forecast months
                prev_revenue = forecast_data[i-1]["revenue"]
            
            growth_rate = ((forecast_data[i]["revenue"] - prev_revenue) / prev_revenue) * 100
            forecast_data[i]["growth_rate"] = round(growth_rate, 2)
        
        # Calculate summary statistics
        total_forecast = sum(f["revenue"] for f in forecast_data)
        avg_growth_rate = sum(f["growth_rate"] for f in forecast_data) / len(forecast_data)
        
        # Format the response
        result = {
            "months_ahead": months_ahead,
            "total_forecast_revenue": round(total_forecast, 2),
            "average_growth_rate": round(avg_growth_rate, 2),
            "historical_data": historical_data,
            "forecast_data": forecast_data
        }
        
        return json.dumps(result, indent=2)
    
    return forecast_revenue 