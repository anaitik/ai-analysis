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

def get_inventory_status_tool():
    @tool("get_inventory_status")
    def get_inventory_status(category: str = "all") -> str:
        """
        Get inventory status, optionally filtered by category.
        Returns stock levels, value, and status summaries.
        """
        # In a real implementation, this would query inventory data
        # For the MVP, we'll generate random but realistic data
        
        # Define product categories
        categories = ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"]
        
        if category != "all" and category not in categories:
            return f"Category '{category}' not found. Available categories: {', '.join(categories)}"
        
        # Generate inventory data
        inventory = []
        for cat in categories:
            if category != "all" and cat != category:
                continue
                
            # Random number of products per category
            num_products = random.randint(5, 15)
            
            for i in range(num_products):
                product_name = f"{cat} Item {i+1}"
                quantity = random.randint(0, 100)
                
                # Determine stock status
                if quantity == 0:
                    status = "Out of Stock"
                elif quantity < 10:
                    status = "Low Stock"
                else:
                    status = "In Stock"
                
                cost = round(random.uniform(50, 500), 2)
                selling_price = round(cost * random.uniform(1.3, 2.0), 2)
                
                inventory.append({
                    "product_id": f"PROD-{random.randint(1000, 9999)}",
                    "product_name": product_name,
                    "category": cat,
                    "quantity": quantity,
                    "status": status,
                    "cost": cost,
                    "selling_price": selling_price,
                    "inventory_value": round(quantity * cost, 2)
                })
        
        # Calculate summary statistics
        total_items = sum(item["quantity"] for item in inventory)
        total_value = sum(item["inventory_value"] for item in inventory)
        
        status_summary = {}
        for status in ["In Stock", "Low Stock", "Out of Stock"]:
            status_items = [item for item in inventory if item["status"] == status]
            status_count = len(status_items)
            status_value = sum(item["inventory_value"] for item in status_items)
            status_summary[status] = {
                "count": status_count,
                "value": round(status_value, 2),
                "percentage": round((status_count / len(inventory) * 100) if inventory else 0, 2)
            }
        
        # Category summary
        category_summary = {}
        for cat in categories:
            if category != "all" and cat != category:
                continue
                
            cat_items = [item for item in inventory if item["category"] == cat]
            cat_count = sum(item["quantity"] for item in cat_items)
            cat_value = sum(item["inventory_value"] for item in cat_items)
            category_summary[cat] = {
                "count": cat_count,
                "value": round(cat_value, 2),
                "percentage": round((cat_count / total_items * 100) if total_items > 0 else 0, 2)
            }
        
        # Format the response
        result = {
            "total_items": total_items,
            "total_value": round(total_value, 2),
            "status_summary": status_summary,
            "category_summary": category_summary,
            "items": [
                {k: (round(v, 2) if k in ["cost", "selling_price", "inventory_value"] else v) for k, v in item.items()}
                for item in inventory
            ]
        }
        
        return json.dumps(result, indent=2)
    
    return get_inventory_status

def check_stock_levels_tool():
    @tool("check_stock_levels")
    def check_stock_levels(threshold: int = 10) -> str:
        """
        Check stock levels and identify items below the specified threshold.
        Returns a list of items that need restocking.
        """
        # In a real implementation, this would query inventory data
        # For the MVP, we'll generate random but realistic data
        
        # Define product categories
        categories = ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"]
        
        # Generate inventory data with sales velocity
        inventory = []
        for cat in categories:
            # Random number of products per category
            num_products = random.randint(5, 15)
            
            for i in range(num_products):
                product_name = f"{cat} Item {i+1}"
                quantity = random.randint(0, 30)
                
                # Determine stock status
                if quantity == 0:
                    status = "Out of Stock"
                elif quantity < threshold:
                    status = "Low Stock"
                else:
                    status = "In Stock"
                
                # Sales velocity (units sold per day)
                sales_velocity = round(random.uniform(0.1, 5.0), 1)
                
                # Days until stockout
                days_until_stockout = int(quantity / sales_velocity) if sales_velocity > 0 else None
                
                cost = round(random.uniform(50, 500), 2)
                selling_price = round(cost * random.uniform(1.3, 2.0), 2)
                
                inventory.append({
                    "product_id": f"PROD-{random.randint(1000, 9999)}",
                    "product_name": product_name,
                    "category": cat,
                    "quantity": quantity,
                    "status": status,
                    "sales_velocity": sales_velocity,
                    "days_until_stockout": days_until_stockout,
                    "cost": cost,
                    "selling_price": selling_price,
                    "inventory_value": round(quantity * cost, 2)
                })
        
        # Filter items below threshold
        below_threshold = [item for item in inventory if item["quantity"] < threshold]
        
        # Calculate summary statistics
        out_of_stock_count = len([item for item in inventory if item["status"] == "Out of Stock"])
        low_stock_count = len([item for item in inventory if item["status"] == "Low Stock"])
        
        # Calculate potential revenue impact of stockouts
        revenue_impact = sum(
            item["sales_velocity"] * item["selling_price"] * 30  # Impact over 30 days
            for item in below_threshold
        )
        
        # Format the response
        result = {
            "threshold": threshold,
            "total_items": len(inventory),
            "items_below_threshold": len(below_threshold),
            "out_of_stock_count": out_of_stock_count,
            "low_stock_count": low_stock_count,
            "monthly_revenue_impact": round(revenue_impact, 2),
            "urgent_items": [item for item in inventory 
                           if isinstance(item["days_until_stockout"], (int, float)) and item["days_until_stockout"] < 7],
            "items_below_threshold": [
                {k: (round(v, 2) if k in ["cost", "selling_price"] else v) for k, v in item.items()}
                for item in below_threshold
            ]
        }
        
        return json.dumps(result, indent=2)
    
    return check_stock_levels

def forecast_inventory_needs_tool():
    @tool("forecast_inventory_needs")
    def forecast_inventory_needs(days_ahead: int = 30) -> str:
        """
        Forecast inventory needs for the specified number of days ahead.
        Returns recommended purchase quantities and timing.
        """
        # In a real implementation, this would use historical data and ML models
        # For the MVP, we'll generate a simple sales-based forecast
        
        # Validate input
        days_ahead = max(7, min(int(days_ahead), 90))
        
        # Define product categories
        categories = ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"]
        
        # Generate top products that need reordering
        forecast_items = []
        
        for cat in categories:
            # Random number of products per category (1-3)
            num_products = random.randint(1, 3)
            
            for i in range(num_products):
                product_name = f"{cat} Item {i+1}"
                
                # Current inventory level
                current_stock = random.randint(5, 50)
                
                # Generate sales velocity with some randomness
                base_velocity = random.uniform(0.5, 5)  # units per day
                
                # Add some day-of-week seasonality
                daily_velocities = []
                for day in range(days_ahead):
                    day_of_week = (datetime.now() + timedelta(days=day)).weekday()
                    
                    # Weekend sales spike for retail
                    weekend_factor = 1.5 if day_of_week >= 5 else 1.0
                    
                    # Add some randomness
                    random_factor = random.uniform(0.8, 1.2)
                    
                    daily_velocity = base_velocity * weekend_factor * random_factor
                    daily_velocities.append(daily_velocity)
                
                # Calculate forecast
                cumulative_sales = np.cumsum(daily_velocities)
                
                # Find stockout day
                stockout_day = next((i for i, sales in enumerate(cumulative_sales) 
                                   if sales >= current_stock), None)
                
                # Reorder point calculation
                lead_time = random.randint(3, 14)  # days to receive new inventory
                reorder_point = base_velocity * lead_time * 1.5  # safety factor
                
                # Economic order quantity (simplified)
                annual_demand = base_velocity * 365
                holding_cost_pct = 0.2  # 20% of item cost
                ordering_cost = 50  # fixed cost per order
                unit_cost = round(random.uniform(50, 500), 2)
                
                eoq = round(np.sqrt((2 * annual_demand * ordering_cost) / 
                                   (unit_cost * holding_cost_pct)), 0)
                
                # Recommended reorder quantity (round to case packs)
                case_pack = random.choice([5, 10, 12, 20, 24, 30, 36, 48, 50])
                reorder_quantity = max(eoq, case_pack)
                reorder_quantity = case_pack * round(reorder_quantity / case_pack)
                
                forecast_items.append({
                    "product_id": f"PROD-{random.randint(1000, 9999)}",
                    "product_name": product_name,
                    "category": cat,
                    "current_stock": current_stock,
                    "daily_sales_rate": round(base_velocity, 2),
                    "days_until_stockout": stockout_day if stockout_day is not None else ">90",
                    "lead_time_days": lead_time,
                    "reorder_point": round(reorder_point, 0),
                    "reorder_quantity": reorder_quantity,
                    "reorder_needed": current_stock <= reorder_point,
                    "unit_cost": unit_cost,
                    "total_cost": round(reorder_quantity * unit_cost, 2),
                    "case_pack": case_pack
                })
        
        # Sort by urgency (days until stockout)
        forecast_items.sort(key=lambda x: x["days_until_stockout"] if isinstance(x["days_until_stockout"], int) else 999)
        
        # Calculate summary statistics
        urgent_reorders = [item for item in forecast_items 
                          if item["reorder_needed"] and 
                          (isinstance(item["days_until_stockout"], int) and item["days_until_stockout"] < 14)]
        
        total_reorder_cost = sum(item["total_cost"] for item in urgent_reorders)
        
        # Format the response
        result = {
            "days_ahead": days_ahead,
            "total_products_analyzed": len(forecast_items),
            "urgent_reorders_needed": len(urgent_reorders),
            "total_reorder_cost": round(total_reorder_cost, 2),
            "urgent_reorders": urgent_reorders,
            "all_forecasts": forecast_items
        }
        
        return json.dumps(result, indent=2)
    
    return forecast_inventory_needs

def get_supplier_data_tool():
    @tool("get_supplier_data")
    def get_supplier_data(supplier_id: str = None) -> str:
        """
        Get supplier information and performance metrics.
        If supplier_id is provided, returns detailed information for that supplier.
        If not, returns summary information for all suppliers.
        """
        # In a real implementation, this would query supplier data
        # For the MVP, we'll generate random but realistic data
        
        # Generate supplier list
        suppliers = []
        supplier_names = [
            "Global Distributors", "Quality Supply Co.", "Reliable Traders", 
            "Fast Logistics", "Best Value Imports", "Local Manufacturers"
        ]
        
        for i, name in enumerate(supplier_names):
            # Generate random performance metrics
            on_time_delivery = random.uniform(0.65, 0.99)
            quality_score = random.uniform(3.0, 5.0)
            price_competitiveness = random.uniform(3.0, 5.0)
            lead_time_days = random.randint(3, 30)
            
            # Last order date between 1-60 days ago
            days_ago = random.randint(1, 60)
            last_order_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            
            # Products supplied (2-5 random products)
            product_categories = random.sample(["Apparel", "Electronics", "Home Goods", "Accessories", "Food"], 
                                              k=random.randint(2, 5))
            
            # Payment terms
            payment_terms = random.choice(["Net 30", "Net 60", "Net 15", "COD"])
            
            # Create supplier
            supplier = {
                "supplier_id": f"SUP-{1000+i}",
                "supplier_name": name,
                "contact_person": f"Contact {i+1}",
                "email": f"contact{i+1}@{name.lower().replace(' ', '')}.com",
                "phone": f"+91-98765-{10000+i}",
                "product_categories": product_categories,
                "on_time_delivery_rate": round(on_time_delivery, 2),
                "quality_score": round(quality_score, 1),
                "price_competitiveness": round(price_competitiveness, 1),
                "average_lead_time_days": lead_time_days,
                "last_order_date": last_order_date,
                "payment_terms": payment_terms,
                "active": random.random() > 0.1  # 90% chance of being active
            }
            
            # Add detailed order history for specific supplier requests
            if supplier_id and supplier["supplier_id"] == supplier_id:
                # Generate last 5 orders
                orders = []
                for j in range(5):
                    order_days_ago = random.randint(j*15, j*15+14)  # Space orders out
                    order_date = (datetime.now() - timedelta(days=order_days_ago)).strftime("%Y-%m-%d")
                    
                    # Order details
                    order_amount = random.uniform(5000, 50000)
                    items_count = random.randint(3, 20)
                    on_time = random.random() > (1 - on_time_delivery)
                    
                    orders.append({
                        "order_id": f"ORD-{10000-j}",
                        "order_date": order_date,
                        "order_amount": round(order_amount, 2),
                        "items_count": items_count,
                        "on_time": on_time,
                        "issues": random.choice(["None", "Quality", "Partial delivery", "None", "None"])
                    })
                
                supplier["recent_orders"] = orders
            
            suppliers.append(supplier)
        
        # If specific supplier requested
        if supplier_id:
            matching_suppliers = [s for s in suppliers if s["supplier_id"] == supplier_id]
            if matching_suppliers:
                return json.dumps(matching_suppliers[0], indent=2)
            else:
                return json.dumps({"error": f"Supplier with ID {supplier_id} not found"}, indent=2)
        
        # Sort suppliers by quality score (descending)
        suppliers.sort(key=lambda x: x["quality_score"], reverse=True)
        
        # Format the response
        result = {
            "total_suppliers": len(suppliers),
            "active_suppliers": len([s for s in suppliers if s["active"]]),
            "suppliers": suppliers
        }
        
        return json.dumps(result, indent=2)
    
    return get_supplier_data 