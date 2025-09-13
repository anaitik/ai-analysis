import logging
import json
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class DataService:
    """
    Service for fetching and processing business data.
    In a real implementation, this would integrate with various data sources.
    For the MVP, we'll simulate data.
    """
    
    def __init__(self):
        self.data_cache = {}
        self.data_updated = {}
    
    async def get_financial_data(self, business_id: str, period: str = "last_30_days") -> Dict[str, Any]:
        """
        Get financial data for a business.
        In a real implementation, this would fetch from accounting software.
        """
        # Check if we have cached data that's less than 1 hour old
        cache_key = f"financial_{business_id}_{period}"
        if (cache_key in self.data_cache and
            cache_key in self.data_updated and
            (datetime.now() - self.data_updated[cache_key]).seconds < 3600):
            return self.data_cache[cache_key]
        
        # Generate synthetic financial data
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
        
        # Generate daily financial data
        data = []
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            revenue = np.random.normal(10000, 2000)  # Daily revenue: mean 10k, std 2k
            cogs = revenue * np.random.normal(0.6, 0.05)  # COGS: ~60% of revenue
            opex = np.random.normal(3000, 500)  # Operating expenses
            profit = revenue - cogs - opex
            
            data.append({
                "date": date,
                "revenue": round(revenue, 2),
                "cogs": round(cogs, 2),
                "opex": round(opex, 2),
                "profit": round(profit, 2)
            })
        
        # Reverse to get chronological order
        data.reverse()
        
        # Calculate aggregates
        total_revenue = sum(d["revenue"] for d in data)
        total_cogs = sum(d["cogs"] for d in data)
        total_opex = sum(d["opex"] for d in data)
        total_profit = sum(d["profit"] for d in data)
        gross_margin = (total_revenue - total_cogs) / total_revenue if total_revenue > 0 else 0
        
        result = {
            "period": period,
            "total_revenue": round(total_revenue, 2),
            "total_cost_of_goods": round(total_cogs, 2),
            "total_operating_expenses": round(total_opex, 2),
            "total_profit": round(total_profit, 2),
            "gross_margin": round(gross_margin * 100, 2),
            "profit_margin": round((total_profit / total_revenue) * 100, 2) if total_revenue > 0 else 0,
            "daily_data": data
        }
        
        # Cache the result
        self.data_cache[cache_key] = result
        self.data_updated[cache_key] = datetime.now()
        
        return result
    
    async def get_inventory_data(self, business_id: str, category: str = "all") -> Dict[str, Any]:
        """
        Get inventory data for a business.
        In a real implementation, this would fetch from inventory management system.
        """
        # Check if we have cached data that's less than 1 hour old
        cache_key = f"inventory_{business_id}_{category}"
        if (cache_key in self.data_cache and
            cache_key in self.data_updated and
            (datetime.now() - self.data_updated[cache_key]).seconds < 3600):
            return self.data_cache[cache_key]
        
        # Define product categories
        categories = ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"]
        
        # Generate inventory data
        inventory = []
        for cat in categories:
            if category != "all" and cat != category:
                continue
                
            # Random number of products per category
            num_products = np.random.randint(5, 15)
            
            for i in range(num_products):
                product_name = f"{cat} Item {i+1}"
                quantity = np.random.randint(0, 100)
                
                # Determine stock status
                if quantity == 0:
                    status = "Out of Stock"
                elif quantity < 10:
                    status = "Low Stock"
                else:
                    status = "In Stock"
                
                cost = round(np.random.uniform(50, 500), 2)
                selling_price = round(cost * np.random.uniform(1.3, 2.0), 2)
                
                inventory.append({
                    "product_id": f"PROD-{np.random.randint(1000, 9999)}",
                    "product_name": product_name,
                    "category": cat,
                    "quantity": quantity,
                    "status": status,
                    "cost": cost,
                    "selling_price": selling_price,
                    "inventory_value": round(quantity * cost, 2)
                })
        
        # Calculate aggregates
        total_items = sum(item["quantity"] for item in inventory)
        total_value = sum(item["inventory_value"] for item in inventory)
        out_of_stock = sum(1 for item in inventory if item["status"] == "Out of Stock")
        low_stock = sum(1 for item in inventory if item["status"] == "Low Stock")
        
        result = {
            "category": category,
            "total_products": len(inventory),
            "total_items": total_items,
            "total_value": round(total_value, 2),
            "out_of_stock_count": out_of_stock,
            "low_stock_count": low_stock,
            "inventory": inventory
        }
        
        # Cache the result
        self.data_cache[cache_key] = result
        self.data_updated[cache_key] = datetime.now()
        
        return result
    
    async def get_customer_data(self, business_id: str, segment: str = "all") -> Dict[str, Any]:
        """
        Get customer data for a business.
        In a real implementation, this would fetch from CRM system.
        """
        # Check if we have cached data that's less than 1 hour old
        cache_key = f"customers_{business_id}_{segment}"
        if (cache_key in self.data_cache and
            cache_key in self.data_updated and
            (datetime.now() - self.data_updated[cache_key]).seconds < 3600):
            return self.data_cache[cache_key]
        
        # Generate customer data
        customers = []
        for i in range(200):  # Generate 200 customers
            # Customer demographics
            gender = np.random.choice(["Male", "Female"])
            age = np.random.randint(18, 75)
            
            # Purchase behavior
            total_purchases = np.random.randint(1, 50)
            lifetime_value = round(total_purchases * np.random.uniform(500, 5000), 2)
            
            # Last purchase (0-365 days ago)
            days_since_last_purchase = np.random.randint(0, 365)
            last_purchase_date = (datetime.now() - timedelta(days=days_since_last_purchase)).strftime("%Y-%m-%d")
            
            # Preferred categories
            categories = np.random.choice(
                ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"],
                size=np.random.randint(1, 4),
                replace=False
            )
            
            # Location
            locations = ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
            location = np.random.choice(locations)
            
            # Create customer
            customer = {
                "customer_id": f"CUST-{10000+i}",
                "gender": gender,
                "age": age,
                "total_purchases": total_purchases,
                "lifetime_value": lifetime_value,
                "days_since_last_purchase": days_since_last_purchase,
                "last_purchase_date": last_purchase_date,
                "preferred_categories": list(categories),
                "location": location,
                "avg_order_value": round(lifetime_value / total_purchases, 2),
                "active": days_since_last_purchase < 90  # Active if purchased in last 90 days
            }
            
            # Filter by segment
            if segment == "vip" and lifetime_value < 50000:
                continue
            elif segment == "active" and days_since_last_purchase >= 90:
                continue
            elif segment == "inactive" and days_since_last_purchase < 90:
                continue
            elif segment == "new" and total_purchases > 2:
                continue
            
            customers.append(customer)
        
        # Calculate aggregates
        total_lifetime_value = sum(c["lifetime_value"] for c in customers)
        active_customers = sum(1 for c in customers if c["active"])
        
        result = {
            "segment": segment,
            "total_customers": len(customers),
            "active_customers": active_customers,
            "inactive_customers": len(customers) - active_customers,
            "total_lifetime_value": round(total_lifetime_value, 2),
            "avg_lifetime_value": round(total_lifetime_value / len(customers), 2) if customers else 0,
            "customers": customers
        }
        
        # Cache the result
        self.data_cache[cache_key] = result
        self.data_updated[cache_key] = datetime.now()
        
        return result

# Initialize the data service
data_service = DataService() 