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

def get_customer_segments_tool():
    @tool("get_customer_segments")
    def get_customer_segments(segment_by: str = "value") -> str:
        """
        Get customer segments based on the specified criterion.
        Valid segment_by values: value, frequency, recency, category, location
        Returns detailed segment information and characteristics.
        """
        # In a real implementation, this would query customer data
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_segments = ["value", "frequency", "recency", "category", "location"]
        if segment_by not in valid_segments:
            return f"Invalid segment_by value. Must be one of: {', '.join(valid_segments)}"
        
        # Generate customer data
        customers = []
        for i in range(200):  # Generate 200 customers
            # Customer demographics
            gender = random.choice(["Male", "Female"])
            age = random.randint(18, 75)
            
            # Purchase behavior
            total_purchases = random.randint(1, 50)
            lifetime_value = round(total_purchases * random.uniform(500, 5000), 2)
            
            # Last purchase (0-365 days ago)
            days_since_last_purchase = random.randint(0, 365)
            last_purchase_date = (datetime.now() - timedelta(days=days_since_last_purchase)).strftime("%Y-%m-%d")
            
            # Preferred categories (1-3 random categories)
            categories = random.sample(["Apparel", "Electronics", "Home Goods", "Accessories", "Food"], 
                                     k=random.randint(1, 3))
            
            # Location
            locations = ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
            location = random.choice(locations)
            
            # Average order value
            avg_order_value = round(lifetime_value / total_purchases, 2)
            
            customers.append({
                "customer_id": f"CUST-{10000+i}",
                "gender": gender,
                "age": age,
                "total_purchases": total_purchases,
                "lifetime_value": lifetime_value,
                "days_since_last_purchase": days_since_last_purchase,
                "last_purchase_date": last_purchase_date,
                "preferred_categories": categories,
                "location": location,
                "avg_order_value": avg_order_value,
                "active": days_since_last_purchase < 90  # Active if purchased in last 90 days
            })
        
        # Create segments based on the specified criterion
        segments = []
        
        if segment_by == "value":
            # RFM segments
            vip = [c for c in customers if c["lifetime_value"] > 100000 and c["days_since_last_purchase"] < 90]
            high_value = [c for c in customers if c["lifetime_value"] > 50000 and c["lifetime_value"] <= 100000]
            medium_value = [c for c in customers if c["lifetime_value"] > 10000 and c["lifetime_value"] <= 50000]
            low_value = [c for c in customers if c["lifetime_value"] <= 10000]
            
            segments = [
                {"name": "VIP", "customers": vip, "avg_value": round(np.mean([c["lifetime_value"] for c in vip]), 2) if vip else 0},
                {"name": "High Value", "customers": high_value, "avg_value": round(np.mean([c["lifetime_value"] for c in high_value]), 2) if high_value else 0},
                {"name": "Medium Value", "customers": medium_value, "avg_value": round(np.mean([c["lifetime_value"] for c in medium_value]), 2) if medium_value else 0},
                {"name": "Low Value", "customers": low_value, "avg_value": round(np.mean([c["lifetime_value"] for c in low_value]), 2) if low_value else 0}
            ]
            
        elif segment_by == "frequency":
            # Frequency segments
            high_frequency = [c for c in customers if c["total_purchases"] > 20]
            medium_frequency = [c for c in customers if c["total_purchases"] > 5 and c["total_purchases"] <= 20]
            low_frequency = [c for c in customers if c["total_purchases"] <= 5]
            
            segments = [
                {"name": "High Frequency", "customers": high_frequency, "avg_purchases": round(np.mean([c["total_purchases"] for c in high_frequency]), 2) if high_frequency else 0},
                {"name": "Medium Frequency", "customers": medium_frequency, "avg_purchases": round(np.mean([c["total_purchases"] for c in medium_frequency]), 2) if medium_frequency else 0},
                {"name": "Low Frequency", "customers": low_frequency, "avg_purchases": round(np.mean([c["total_purchases"] for c in low_frequency]), 2) if low_frequency else 0}
            ]
            
        elif segment_by == "recency":
            # Recency segments
            active = [c for c in customers if c["days_since_last_purchase"] <= 30]
            engaged = [c for c in customers if c["days_since_last_purchase"] > 30 and c["days_since_last_purchase"] <= 90]
            at_risk = [c for c in customers if c["days_since_last_purchase"] > 90 and c["days_since_last_purchase"] <= 180]
            churned = [c for c in customers if c["days_since_last_purchase"] > 180]
            
            segments = [
                {"name": "Active", "customers": active, "avg_days": round(np.mean([c["days_since_last_purchase"] for c in active]), 2) if active else 0},
                {"name": "Engaged", "customers": engaged, "avg_days": round(np.mean([c["days_since_last_purchase"] for c in engaged]), 2) if engaged else 0},
                {"name": "At Risk", "customers": at_risk, "avg_days": round(np.mean([c["days_since_last_purchase"] for c in at_risk]), 2) if at_risk else 0},
                {"name": "Churned", "customers": churned, "avg_days": round(np.mean([c["days_since_last_purchase"] for c in churned]), 2) if churned else 0}
            ]
            
        elif segment_by == "category":
            # Category preference segments
            categories = ["Apparel", "Electronics", "Home Goods", "Accessories", "Food"]
            category_segments = []
            
            for cat in categories:
                cat_customers = [c for c in customers if cat in c["preferred_categories"]]
                if cat_customers:
                    category_segments.append({
                        "name": f"{cat} Enthusiasts", 
                        "customers": cat_customers, 
                        "avg_value": round(np.mean([c["lifetime_value"] for c in cat_customers]), 2)
                    })
            
            segments = category_segments
            
        elif segment_by == "location":
            # Location segments
            locations = ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
            location_segments = []
            
            for loc in locations:
                loc_customers = [c for c in customers if c["location"] == loc]
                if loc_customers:
                    location_segments.append({
                        "name": f"{loc} Customers", 
                        "customers": loc_customers, 
                        "avg_value": round(np.mean([c["lifetime_value"] for c in loc_customers]), 2),
                        "count": len(loc_customers)
                    })
            
            # Sort by count
            location_segments.sort(key=lambda x: x["count"], reverse=True)
            segments = location_segments
        
        # Prepare the summary (simplified to avoid too much data)
        segments_summary = []
        for segment in segments:
            customers_sample = segment["customers"][:5] if segment["customers"] else []
            segment_summary = {
                "name": segment["name"],
                "count": len(segment["customers"]),
                "percentage": round(len(segment["customers"]) / len(customers) * 100, 2) if customers else 0,
                "metrics": {k: v for k, v in segment.items() if k not in ["name", "customers"]}
            }
            
            # Calculate additional segment metrics
            if segment["customers"]:
                segment_summary["avg_age"] = round(np.mean([c["age"] for c in segment["customers"]]), 2)
                segment_summary["avg_lifetime_value"] = round(np.mean([c["lifetime_value"] for c in segment["customers"]]), 2)
                segment_summary["avg_order_value"] = round(np.mean([c["avg_order_value"] for c in segment["customers"]]), 2)
                segment_summary["active_percentage"] = round(len([c for c in segment["customers"] if c["active"]]) / len(segment["customers"]) * 100, 2)
            
            segments_summary.append(segment_summary)
        
        # Format the response
        result = {
            "segment_by": segment_by,
            "total_customers": len(customers),
            "active_customers": len([c for c in customers if c["active"]]),
            "segments": segments_summary
        }
        
        return json.dumps(result, indent=2)
    
    return get_customer_segments

def get_customer_lifetime_value_tool():
    @tool("get_customer_lifetime_value")
    def get_customer_lifetime_value(customer_id: str = None, segment: str = None) -> str:
        """
        Get customer lifetime value analysis.
        If customer_id is provided, returns CLV for that specific customer.
        If segment is provided, returns CLV analysis for that segment.
        Returns CLV metrics and improvement recommendations.
        """
        # In a real implementation, this would query customer data
        # For the MVP, we'll generate random but realistic data
        
        # Generate customer data
        customers = []
        for i in range(100):  # Generate 100 customers
            # Customer demographics
            gender = random.choice(["Male", "Female"])
            age = random.randint(18, 75)
            
            # Purchase behavior
            years_as_customer = random.uniform(0.5, 5)
            purchases_per_year = random.uniform(1, 12)
            total_purchases = int(years_as_customer * purchases_per_year)
            
            # Average order value varies by segment
            segments = ["Premium", "Standard", "Budget"]
            customer_segment = random.choice(segments)
            
            if customer_segment == "Premium":
                avg_order_value = random.uniform(3000, 10000)
            elif customer_segment == "Standard":
                avg_order_value = random.uniform(1000, 3000)
            else:  # Budget
                avg_order_value = random.uniform(300, 1000)
            
            # Calculate CLV
            annual_revenue = purchases_per_year * avg_order_value
            profit_margin = random.uniform(0.15, 0.4)
            annual_profit = annual_revenue * profit_margin
            
            # Retention probability decreases for newer customers
            retention_probability = min(0.9, 0.6 + years_as_customer * 0.05)
            
            # Simple CLV calculation: Annual profit / (1 - retention rate)
            # With a 5-year cap
            discount_rate = 0.1  # 10% discount rate
            clv_5_year = 0
            for year in range(5):
                year_probability = retention_probability ** year
                year_profit = annual_profit * year_probability
                year_discounted_profit = year_profit / ((1 + discount_rate) ** year)
                clv_5_year += year_discounted_profit
            
            # Generate a specific customer ID if requested
            if customer_id and i == 0:
                cust_id = customer_id
            else:
                cust_id = f"CUST-{10000+i}"
            
            customers.append({
                "customer_id": cust_id,
                "gender": gender,
                "age": age,
                "segment": customer_segment,
                "years_as_customer": round(years_as_customer, 2),
                "purchases_per_year": round(purchases_per_year, 2),
                "total_purchases": total_purchases,
                "avg_order_value": round(avg_order_value, 2),
                "annual_revenue": round(annual_revenue, 2),
                "profit_margin": round(profit_margin, 2),
                "annual_profit": round(annual_profit, 2),
                "retention_probability": round(retention_probability, 2),
                "customer_lifetime_value": round(clv_5_year, 2)
            })
        
        # If specific customer requested
        if customer_id:
            matching_customers = [c for c in customers if c["customer_id"] == customer_id]
            if matching_customers:
                customer = matching_customers[0]
                
                # Improvement recommendations
                recommendations = []
                
                if customer["retention_probability"] < 0.8:
                    recommendations.append("Implement a loyalty program to improve retention.")
                
                if customer["purchases_per_year"] < 6:
                    recommendations.append("Send targeted promotions to increase purchase frequency.")
                
                if customer["avg_order_value"] < customer["annual_revenue"] * 0.2:
                    recommendations.append("Cross-sell and upsell opportunities to increase average order value.")
                
                result = {
                    "customer_id": customer["customer_id"],
                    "segment": customer["segment"],
                    "customer_lifetime_value": customer["customer_lifetime_value"],
                    "annual_profit": customer["annual_profit"],
                    "purchases_per_year": customer["purchases_per_year"],
                    "avg_order_value": customer["avg_order_value"],
                    "retention_probability": customer["retention_probability"],
                    "improvement_recommendations": recommendations,
                    "potential_clv_increase": round(customer["customer_lifetime_value"] * random.uniform(0.2, 0.5), 2)
                }
                
                return json.dumps(result, indent=2)
            else:
                return json.dumps({"error": f"Customer with ID {customer_id} not found"}, indent=2)
        
        # If segment analysis requested
        if segment:
            matching_customers = [c for c in customers if c["segment"] == segment]
            if matching_customers:
                avg_clv = round(np.mean([c["customer_lifetime_value"] for c in matching_customers]), 2)
                avg_retention = round(np.mean([c["retention_probability"] for c in matching_customers]), 2)
                avg_annual_profit = round(np.mean([c["annual_profit"] for c in matching_customers]), 2)
                
                result = {
                    "segment": segment,
                    "customer_count": len(matching_customers),
                    "average_clv": avg_clv,
                    "average_annual_profit": avg_annual_profit,
                    "average_retention": avg_retention,
                    "clv_distribution": {
                        "min": round(min([c["customer_lifetime_value"] for c in matching_customers]), 2),
                        "max": round(max([c["customer_lifetime_value"] for c in matching_customers]), 2),
                        "median": round(np.median([c["customer_lifetime_value"] for c in matching_customers]), 2)
                    },
                    "improvement_recommendations": [
                        f"Focus on improving {segment} segment retention to increase CLV",
                        f"Develop {segment}-specific loyalty rewards to incentivize repeat purchases",
                        f"Create premium upsell paths for high-value {segment} customers"
                    ]
                }
                
                return json.dumps(result, indent=2)
            else:
                return json.dumps({"error": f"Segment '{segment}' not found"}, indent=2)
        
        # Overall CLV analysis
        segments = {}
        for seg in ["Premium", "Standard", "Budget"]:
            seg_customers = [c for c in customers if c["segment"] == seg]
            if seg_customers:
                segments[seg] = {
                    "count": len(seg_customers),
                    "average_clv": round(np.mean([c["customer_lifetime_value"] for c in seg_customers]), 2),
                    "average_retention": round(np.mean([c["retention_probability"] for c in seg_customers]), 2),
                    "percentage": round(len(seg_customers) / len(customers) * 100, 2)
                }
        
        overall_avg_clv = round(np.mean([c["customer_lifetime_value"] for c in customers]), 2)
        top_customers = sorted(customers, key=lambda c: c["customer_lifetime_value"], reverse=True)[:10]
        
        result = {
            "overall_average_clv": overall_avg_clv,
            "segment_analysis": segments,
            "top_customers": [
                {
                    "customer_id": c["customer_id"],
                    "segment": c["segment"],
                    "clv": c["customer_lifetime_value"],
                    "retention_probability": c["retention_probability"]
                }
                for c in top_customers
            ],
            "improvement_recommendations": [
                "Implement tiered loyalty program to increase retention across all segments",
                "Focus marketing budget on acquiring more Premium segment customers",
                "Develop upgrade paths to move Standard customers to Premium segment",
                "Create personalized retention campaigns for top 20% of customers by CLV"
            ]
        }
        
        return json.dumps(result, indent=2)
    
    return get_customer_lifetime_value

def get_customer_acquisition_cost_tool():
    @tool("get_customer_acquisition_cost")
    def get_customer_acquisition_cost(period: str = "last_6_months", channel: str = "all") -> str:
        """
        Get customer acquisition cost analysis.
        period can be: last_month, last_3_months, last_6_months, last_year
        channel can be: all, social, search, email, referral, direct
        Returns CAC metrics and channel effectiveness.
        """
        # In a real implementation, this would query marketing data
        # For the MVP, we'll generate random but realistic data
        
        # Determine months to analyze based on period
        if period == "last_month":
            months = 1
        elif period == "last_3_months":
            months = 3
        elif period == "last_6_months":
            months = 6
        elif period == "last_year":
            months = 12
        else:
            months = 6  # Default to 6 months
        
        # Marketing channels
        channels = ["Social Media", "Search", "Email", "Referral", "Direct"]
        
        # Filter to specific channel if requested
        if channel != "all":
            channel_map = {
                "social": "Social Media",
                "search": "Search",
                "email": "Email",
                "referral": "Referral",
                "direct": "Direct"
            }
            
            if channel in channel_map:
                channels = [channel_map[channel]]
            else:
                return f"Invalid channel. Must be one of: all, {', '.join(channel_map.keys())}"
        
        # Generate data for each channel
        channel_data = {}
        total_customers = 0
        total_spend = 0
        
        for ch in channels:
            # Base values vary by channel
            if ch == "Social Media":
                base_spend = random.uniform(50000, 150000)
                base_cac = random.uniform(800, 1500)
            elif ch == "Search":
                base_spend = random.uniform(30000, 100000)
                base_cac = random.uniform(600, 1200)
            elif ch == "Email":
                base_spend = random.uniform(10000, 30000)
                base_cac = random.uniform(200, 600)
            elif ch == "Referral":
                base_spend = random.uniform(5000, 20000)
                base_cac = random.uniform(300, 800)
            else:  # Direct
                base_spend = random.uniform(15000, 50000)
                base_cac = random.uniform(500, 1000)
            
            # Monthly data
            monthly_data = []
            channel_customers = 0
            channel_spend = 0
            
            for month in range(months):
                # Month date (first day of month)
                month_date = (datetime.now().replace(day=1) - timedelta(days=30*(months-1-month))).strftime("%Y-%m-%d")
                
                # Apply some monthly variation
                spend_factor = random.uniform(0.8, 1.2)
                cac_factor = random.uniform(0.9, 1.1)
                
                # Calculate month's metrics
                spend = base_spend * spend_factor
                cac = base_cac * cac_factor
                customers = int(spend / cac)
                
                monthly_data.append({
                    "month": month_date,
                    "marketing_spend": round(spend, 2),
                    "customers_acquired": customers,
                    "cac": round(spend / customers if customers > 0 else 0, 2)
                })
                
                # Update totals
                channel_customers += customers
                channel_spend += spend
            
            # Track channel totals
            channel_data[ch] = {
                "monthly_data": monthly_data,
                "total_customers": channel_customers,
                "total_spend": round(channel_spend, 2),
                "average_cac": round(channel_spend / channel_customers if channel_customers > 0 else 0, 2)
            }
            
            total_customers += channel_customers
            total_spend += channel_spend
        
        # Overall CAC
        overall_cac = round(total_spend / total_customers if total_customers > 0 else 0, 2)
        
        # Format the response
        result = {
            "period": period,
            "channel": channel,
            "total_marketing_spend": round(total_spend, 2),
            "total_customers_acquired": total_customers,
            "overall_cac": overall_cac,
            "channel_breakdown": {
                ch: {
                    "customers": data["total_customers"],
                    "spend": data["total_spend"],
                    "cac": data["average_cac"],
                    "monthly_trend": data["monthly_data"]
                }
                for ch, data in channel_data.items()
            }
        }
        
        return json.dumps(result, indent=2)
    
    return get_customer_acquisition_cost

def get_retention_rate_tool():
    @tool("get_retention_rate")
    def get_retention_rate(period: str = "monthly", cohort: str = "all") -> str:
        """
        Get customer retention rate analysis.
        period can be: monthly, quarterly, yearly
        cohort can be: all, new, existing
        Returns retention metrics and cohort analysis.
        """
        # In a real implementation, this would query customer data
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_periods = ["monthly", "quarterly", "yearly"]
        if period not in valid_periods:
            return f"Invalid period value. Must be one of: {', '.join(valid_periods)}"
        
        valid_cohorts = ["all", "new", "existing"]
        if cohort not in valid_cohorts:
            return f"Invalid cohort value. Must be one of: {', '.join(valid_cohorts)}"
        
        # Determine number of periods to analyze
        if period == "monthly":
            num_periods = 12
            period_name = "Month"
        elif period == "quarterly":
            num_periods = 4
            period_name = "Quarter"
        else:  # yearly
            num_periods = 3
            period_name = "Year"
        
        # Generate retention data
        retention_data = []
        overall_retention = 0
        
        for i in range(num_periods):
            # Period name
            if period == "monthly":
                period_date = (datetime.now().replace(day=1) - timedelta(days=30*i)).strftime("%Y-%m")
            elif period == "quarterly":
                current_quarter = (datetime.now().month - 1) // 3 + 1
                period_date = f"{datetime.now().year}-Q{((current_quarter - i - 1) % 4) + 1}"
            else:  # yearly
                period_date = str(datetime.now().year - i)
            
            # Base retention varies by period
            if period == "monthly":
                base_retention = random.uniform(0.85, 0.95)
            elif period == "quarterly":
                base_retention = random.uniform(0.75, 0.9)
            else:  # yearly
                base_retention = random.uniform(0.65, 0.85)
            
            # New vs existing retention
            new_retention = base_retention * random.uniform(0.9, 1.0)
            existing_retention = base_retention * random.uniform(1.0, 1.1)
            
            # Customer counts
            total_customers = random.randint(500, 2000)
            new_customers = int(total_customers * random.uniform(0.1, 0.3))
            existing_customers = total_customers - new_customers
            
            # Calculate retained customers
            retained_new = int(new_customers * new_retention)
            retained_existing = int(existing_customers * existing_retention)
            total_retained = retained_new + retained_existing
            
            # Overall retention rate
            overall_rate = total_retained / total_customers
            
            period_data = {
                "period": period_date,
                "total_customers": total_customers,
                "total_retained": total_retained,
                "overall_retention_rate": round(overall_rate, 4),
                "new_customers": {
                    "count": new_customers,
                    "retained": retained_new,
                    "retention_rate": round(new_retention, 4)
                },
                "existing_customers": {
                    "count": existing_customers,
                    "retained": retained_existing,
                    "retention_rate": round(existing_retention, 4)
                }
            }
            
            retention_data.append(period_data)
            overall_retention += overall_rate
        
        # Calculate average retention
        average_retention = overall_retention / num_periods
        
        # Filter data if specific cohort requested
        if cohort == "new":
            cohort_data = [
                {
                    "period": d["period"],
                    "customers": d["new_customers"]["count"],
                    "retained": d["new_customers"]["retained"],
                    "retention_rate": d["new_customers"]["retention_rate"]
                }
                for d in retention_data
            ]
            avg_cohort_retention = sum(d["new_customers"]["retention_rate"] for d in retention_data) / num_periods
        elif cohort == "existing":
            cohort_data = [
                {
                    "period": d["period"],
                    "customers": d["existing_customers"]["count"],
                    "retained": d["existing_customers"]["retained"],
                    "retention_rate": d["existing_customers"]["retention_rate"]
                }
                for d in retention_data
            ]
            avg_cohort_retention = sum(d["existing_customers"]["retention_rate"] for d in retention_data) / num_periods
        else:  # all
            cohort_data = [
                {
                    "period": d["period"],
                    "customers": d["total_customers"],
                    "retained": d["total_retained"],
                    "retention_rate": d["overall_retention_rate"]
                }
                for d in retention_data
            ]
            avg_cohort_retention = average_retention
        
        # Format the response
        result = {
            "period_type": period,
            "cohort": cohort,
            "average_retention_rate": round(avg_cohort_retention, 4),
            "retention_trend": cohort_data
        }
        
        # Add retention improvement recommendations
        if avg_cohort_retention < 0.8:
            improvement_level = "significant"
        elif avg_cohort_retention < 0.9:
            improvement_level = "moderate"
        else:
            improvement_level = "minor"
        
        recommendations = []
        if cohort == "new" or cohort == "all":
            recommendations.append("Implement an onboarding email sequence to better educate new customers")
            recommendations.append("Offer first-time customer incentives for second purchase")
            recommendations.append("Survey new customers after first month to identify improvement areas")
        
        if cohort == "existing" or cohort == "all":
            recommendations.append("Create a VIP program for repeat customers")
            recommendations.append("Develop predictive models to identify at-risk customers before they churn")
            recommendations.append("Implement personalized re-engagement campaigns based on purchase history")
        
        result["improvement_opportunity"] = improvement_level
        result["recommendations"] = recommendations
        
        return json.dumps(result, indent=2)
    
    return get_retention_rate 