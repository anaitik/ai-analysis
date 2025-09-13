import logging
import json
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from langchain.tools import tool

logger = logging.getLogger(__name__)

def analyze_trend_tool():
    @tool("analyze_trend")
    def analyze_trend(metric: str, period: str = "last_12_months") -> str:
        """
        Analyze trends for a specific business metric.
        metric can be: revenue, profit, customers, orders, aov (average order value)
        period can be: last_6_months, last_12_months, last_3_years
        Returns trend analysis with insights.
        """
        # In a real implementation, this would query business data
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_metrics = ["revenue", "profit", "customers", "orders", "aov"]
        if metric not in valid_metrics:
            return f"Invalid metric. Must be one of: {', '.join(valid_metrics)}"
        
        # Determine time periods to analyze
        if period == "last_6_months":
            months = 6
        elif period == "last_12_months":
            months = 12
        elif period == "last_3_years":
            months = 36
        else:
            months = 12  # Default to 12 months
        
        # Generate monthly data with seasonality and trend
        monthly_data = []
        dates = []
        
        for i in range(months):
            # Calculate the month
            current_date = datetime.now().replace(day=1) - timedelta(days=30*(months-i-1))
            dates.append(current_date.strftime("%Y-%m"))
            
            # Month and year for seasonality calculations
            month_num = current_date.month
            
            # Baseline values vary by metric
            if metric == "revenue":
                base_value = 300000  # Base monthly revenue
                growth_rate = 0.02   # 2% monthly growth
                noise_factor = 0.1   # 10% random variation
            elif metric == "profit":
                base_value = 90000   # Base monthly profit
                growth_rate = 0.015  # 1.5% monthly growth
                noise_factor = 0.15  # 15% random variation
            elif metric == "customers":
                base_value = 500     # Base monthly new customers
                growth_rate = 0.025  # 2.5% monthly growth
                noise_factor = 0.12  # 12% random variation
            elif metric == "orders":
                base_value = 800     # Base monthly orders
                growth_rate = 0.018  # 1.8% monthly growth
                noise_factor = 0.08  # 8% random variation
            else:  # aov
                base_value = 375     # Base average order value
                growth_rate = 0.01   # 1% monthly growth
                noise_factor = 0.05  # 5% random variation
            
            # Apply growth trend
            trend_factor = (1 + growth_rate) ** i
            
            # Apply seasonality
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
            
            # Add special events (festivals, promotions, etc.)
            special_event = random.random() < 0.1  # 10% chance of special event
            special_factor = 1.2 if special_event else 1.0
            
            # Apply random noise
            noise = random.uniform(1 - noise_factor, 1 + noise_factor)
            
            # Calculate final value
            value = base_value * trend_factor * seasonal_factor * special_factor * noise
            
            # Append to data
            monthly_data.append(round(value, 2))
        
        # Create a pandas DataFrame for analysis
        df = pd.DataFrame({
            'date': dates,
            'value': monthly_data
        })
        
        # Calculate metrics
        current_value = df['value'].iloc[-1]
        previous_value = df['value'].iloc[-2] if len(df) > 1 else 0
        
        mom_change = (current_value - previous_value) / previous_value if previous_value > 0 else 0
        
        if months >= 12:
            yoy_value = df['value'].iloc[-12] if len(df) >= 12 else 0
            yoy_change = (current_value - yoy_value) / yoy_value if yoy_value > 0 else 0
        else:
            yoy_change = None
        
        # Calculate trend using simple linear regression
        df['x'] = range(len(df))
        X = df['x'].values.reshape(-1, 1)
        y = df['value'].values
        
        # Simple linear regression for trend
        n = len(X)
        x_mean = X.mean()
        y_mean = y.mean()
        
        numerator = sum((X[i] - x_mean) * (y[i] - y_mean) for i in range(n))
        denominator = sum((X[i] - x_mean) ** 2 for i in range(n))
        
        slope = numerator / denominator if denominator != 0 else 0
        intercept = y_mean - slope * x_mean
        
        trend_direction = "upward" if slope > 0 else "downward" if slope < 0 else "flat"
        trend_strength = abs(slope) / y_mean if y_mean != 0 else 0
        
        # Qualitative trend description
        if trend_strength < 0.01:
            trend_description = "relatively flat"
        elif trend_strength < 0.03:
            trend_description = f"slight {trend_direction}"
        elif trend_strength < 0.08:
            trend_description = f"moderate {trend_direction}"
        else:
            trend_description = f"strong {trend_direction}"
        
        # Format the response
        result = {
            "metric": metric,
            "period": period,
            "current_value": round(current_value, 2),
            "mom_change": round(mom_change * 100, 2),
            "yoy_change": round(yoy_change * 100, 2) if yoy_change is not None else None,
            "trend_description": trend_description,
            "monthly_data": [
                {"date": date, "value": round(value, 2)}
                for date, value in zip(dates, monthly_data)
            ]
        }
        
        # Add insights
        insights = []
        
        # General trend insight
        insights.append(f"{metric.capitalize()} shows a {trend_description} trend over the {period}.")
        
        # Month-over-month insight
        mom_change_str = f"{abs(round(mom_change * 100, 2))}% {'increase' if mom_change > 0 else 'decrease'}"
        insights.append(f"Month-over-month {mom_change_str} in {metric}.")
        
        # Year-over-year insight
        if yoy_change is not None:
            yoy_change_str = f"{abs(round(yoy_change * 100, 2))}% {'increase' if yoy_change > 0 else 'decrease'}"
            insights.append(f"Year-over-year {yoy_change_str} in {metric}.")
        
        # Seasonality insight
        high_months = [datetime(2000, m, 1).strftime('%B') for m, f in seasonal_factors.items() if f > 1.1]
        if high_months:
            insights.append(f"Highest {metric} typically occurs in {', '.join(high_months)}.")
        
        # Add recommendations based on metric
        if metric == "revenue" and trend_direction == "downward":
            insights.append("Recommendation: Review pricing strategy and explore new revenue streams.")
        elif metric == "profit" and trend_direction == "downward":
            insights.append("Recommendation: Analyze cost structure and identify areas for cost reduction.")
        elif metric == "customers" and trend_direction == "downward":
            insights.append("Recommendation: Invest in customer acquisition channels and enhance retention strategies.")
        
        result["insights"] = insights
        result["visualization_hint"] = f"line_chart:{metric}_over_time"
        
        return json.dumps(result, indent=2)
    
    return analyze_trend

def create_forecast_tool():
    @tool("create_forecast")
    def create_forecast(metric: str, months_ahead: int = 3) -> str:
        """
        Create a forecast for a business metric.
        metric can be: revenue, profit, customers, orders
        months_ahead: number of months to forecast (1-12)
        Returns forecast with prediction intervals and key drivers.
        """
        # In a real implementation, this would use proper forecasting models
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_metrics = ["revenue", "profit", "customers", "orders"]
        if metric not in valid_metrics:
            return f"Invalid metric. Must be one of: {', '.join(valid_metrics)}"
        
        # Validate forecast period
        if months_ahead < 1 or months_ahead > 12:
            return "Forecast period must be between 1 and 12 months"
        
        # Generate historical data (last 12 months) for context
        historical_months = 12
        historical_data = []
        
        current_date = datetime.now().replace(day=1)
        
        for i in range(historical_months):
            month_date = current_date - timedelta(days=30*(historical_months-i))
            month_str = month_date.strftime("%Y-%m")
            
            # Baseline values vary by metric
            if metric == "revenue":
                base_value = 300000  # Base monthly revenue
                growth_rate = 0.02   # 2% monthly growth
                noise_factor = 0.1   # 10% random variation
            elif metric == "profit":
                base_value = 90000   # Base monthly profit
                growth_rate = 0.015  # 1.5% monthly growth
                noise_factor = 0.15  # 15% random variation
            elif metric == "customers":
                base_value = 500     # Base monthly new customers
                growth_rate = 0.025  # 2.5% monthly growth
                noise_factor = 0.12  # 12% random variation
            else:  # orders
                base_value = 800     # Base monthly orders
                growth_rate = 0.018  # 1.8% monthly growth
                noise_factor = 0.08  # 8% random variation
            
            # Apply growth trend
            trend_factor = (1 + growth_rate) ** i
            
            # Apply seasonality
            month_num = month_date.month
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
            
            # Apply random noise
            noise = random.uniform(1 - noise_factor, 1 + noise_factor)
            
            # Calculate final value
            value = base_value * trend_factor * seasonal_factor * noise
            
            # Append to data
            historical_data.append({
                "month": month_str,
                "value": round(value, 2)
            })
        
        # Generate forecast data
        forecast_data = []
        
        # Identify key drivers for the forecast
        drivers = []
        if random.random() < 0.7:  # 70% chance of seasonal impact
            drivers.append({
                "name": "Seasonality",
                "impact": random.choice(["positive", "negative"]),
                "magnitude": random.choice(["strong", "moderate", "slight"])
            })
        
        if random.random() < 0.5:  # 50% chance of market trends
            drivers.append({
                "name": "Market Trends",
                "impact": random.choice(["positive", "negative"]),
                "magnitude": random.choice(["strong", "moderate", "slight"])
            })
        
        if random.random() < 0.3:  # 30% chance of competitive landscape
            drivers.append({
                "name": "Competitive Landscape",
                "impact": random.choice(["positive", "negative"]),
                "magnitude": random.choice(["strong", "moderate", "slight"])
            })
        
        # Add a custom driver based on metric
        if metric == "revenue":
            drivers.append({
                "name": "Pricing Strategy Changes",
                "impact": random.choice(["positive", "negative"]),
                "magnitude": random.choice(["strong", "moderate", "slight"])
            })
        elif metric == "customers":
            drivers.append({
                "name": "Marketing Campaign Effectiveness",
                "impact": random.choice(["positive", "negative"]),
                "magnitude": random.choice(["strong", "moderate", "slight"])
            })
        
        # Calculate overall driver impact on forecast
        positive_drivers = sum(1 for d in drivers if d["impact"] == "positive")
        negative_drivers = sum(1 for d in drivers if d["impact"] == "negative")
        
        # Adjust baseline forecast based on drivers
        driver_factor = 1.0
        if positive_drivers > negative_drivers:
            driver_factor = 1.0 + 0.05 * (positive_drivers - negative_drivers)
        elif negative_drivers > positive_drivers:
            driver_factor = 1.0 - 0.05 * (negative_drivers - positive_drivers)
        
        # Generate forecast for each month
        for i in range(1, months_ahead + 1):
            month_date = current_date + timedelta(days=30*i)
            month_str = month_date.strftime("%Y-%m")
            
            # Base forecast from historical trend
            last_value = historical_data[-1]["value"]
            
            # Apply growth rate from historical data
            avg_growth = (historical_data[-1]["value"] / historical_data[0]["value"]) ** (1/historical_months) - 1
            trend_value = last_value * (1 + avg_growth) ** i
            
            # Apply seasonality
            month_num = month_date.month
            seasonal_factor = seasonal_factors[month_num]
            
            # Increase uncertainty as we look further into the future
            uncertainty_factor = 1 + (i * 0.02)
            lower_bound = trend_value * seasonal_factor * driver_factor / uncertainty_factor
            upper_bound = trend_value * seasonal_factor * driver_factor * uncertainty_factor
            forecast_value = (lower_bound + upper_bound) / 2
            
            # Create forecast point
            forecast_data.append({
                "month": month_str,
                "forecast": round(forecast_value, 2),
                "lower_bound": round(lower_bound, 2),
                "upper_bound": round(upper_bound, 2),
                "confidence": round(90 - i * 5, 0)  # Confidence decreases with time
            })
        
        # Format the response
        result = {
            "metric": metric,
            "months_ahead": months_ahead,
            "historical_data": historical_data,
            "forecast_data": forecast_data,
            "key_drivers": drivers,
            "overall_trend": "increasing" if avg_growth > 0 else "decreasing",
            "avg_growth_rate": round(avg_growth * 100, 2),
            "visualization_hint": f"forecast_chart:{metric}_forecast"
        }
        
        return json.dumps(result, indent=2)
    
    return create_forecast

def identify_anomalies_tool():
    @tool("identify_anomalies")
    def identify_anomalies(metric: str, period: str = "last_30_days") -> str:
        """
        Identify anomalies in business data.
        metric can be: revenue, orders, website_traffic, conversion_rate
        period can be: last_7_days, last_30_days, last_90_days
        Returns anomalies with severity and potential causes.
        """
        # In a real implementation, this would use anomaly detection algorithms
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_metrics = ["revenue", "orders", "website_traffic", "conversion_rate"]
        if metric not in valid_metrics:
            return f"Invalid metric. Must be one of: {', '.join(valid_metrics)}"
        
        # Determine time period
        if period == "last_7_days":
            days = 7
        elif period == "last_30_days":
            days = 30
        elif period == "last_90_days":
            days = 90
        else:
            days = 30  # Default to 30 days
        
        # Generate daily data
        daily_data = []
        
        for i in range(days):
            day_date = datetime.now() - timedelta(days=days-i-1)
            day_str = day_date.strftime("%Y-%m-%d")
            
            # Baseline values vary by metric
            if metric == "revenue":
                base_value = 10000  # Base daily revenue
                noise_factor = 0.2   # 20% random variation
            elif metric == "orders":
                base_value = 25     # Base daily orders
                noise_factor = 0.15  # 15% random variation
            elif metric == "website_traffic":
                base_value = 500    # Base daily visitors
                noise_factor = 0.25  # 25% random variation
            else:  # conversion_rate
                base_value = 0.03   # Base 3% conversion rate
                noise_factor = 0.1   # 10% random variation
            
            # Weekend effect
            weekday = day_date.weekday()
            is_weekend = weekday >= 5  # 5 = Saturday, 6 = Sunday
            weekend_factor = 1.3 if is_weekend else 1.0
            
            # Apply random noise
            noise = random.uniform(1 - noise_factor, 1 + noise_factor)
            
            # Inject anomalies occasionally
            is_anomaly = random.random() < 0.1  # 10% chance of anomaly
            anomaly_factor = random.choice([0.5, 2.0]) if is_anomaly else 1.0
            
            # Calculate final value
            value = base_value * weekend_factor * noise * anomaly_factor
            
            # Round differently based on metric
            if metric == "conversion_rate":
                value = round(value, 4)
            else:
                value = round(value, 2)
            
            # Append to data
            daily_data.append({
                "date": day_str,
                "value": value,
                "is_weekend": is_weekend
            })
        
        # Calculate metrics for anomaly detection
        df = pd.DataFrame(daily_data)
        
        # Separate weekends and weekdays for better baseline
        weekday_values = df[~df['is_weekend']]['value']
        weekend_values = df[df['is_weekend']]['value']
        
        # Calculate baselines
        weekday_mean = weekday_values.mean()
        weekday_std = weekday_values.std()
        weekend_mean = weekend_values.mean() if len(weekend_values) > 0 else weekday_mean
        weekend_std = weekend_values.std() if len(weekend_values) > 0 else weekday_std
        
        # Detect anomalies
        anomalies = []
        
        for day in daily_data:
            if day["is_weekend"]:
                mean = weekend_mean
                std = weekend_std
            else:
                mean = weekday_mean
                std = weekday_std
            
            # Z-score
            z_score = (day["value"] - mean) / std if std > 0 else 0
            
            # Anomaly if |z-score| > 2
            if abs(z_score) > 2:
                # Determine severity
                if abs(z_score) > 3:
                    severity = "high"
                else:
                    severity = "medium"
                
                # Direction
                direction = "spike" if z_score > 0 else "drop"
                
                # Generate potential causes
                causes = []
                
                if direction == "spike":
                    if metric == "revenue":
                        causes.extend(["Successful promotion", "High-value purchase", "Seasonal event"])
                    elif metric == "orders":
                        causes.extend(["Successful marketing campaign", "Product featured in media", "Competitor stockout"])
                    elif metric == "website_traffic":
                        causes.extend(["Social media mention", "Search algorithm change", "External link from popular site"])
                    else:  # conversion_rate
                        causes.extend(["Effective site update", "Targeted promotion", "Improved checkout process"])
                else:  # drop
                    if metric == "revenue":
                        causes.extend(["Technical issue with payments", "Price display error", "Inventory issues"])
                    elif metric == "orders":
                        causes.extend(["Website outage", "Competitor promotion", "Inventory issues"])
                    elif metric == "website_traffic":
                        causes.extend(["Tracking error", "SEO penalty", "Broken marketing links"])
                    else:  # conversion_rate
                        causes.extend(["Checkout process issue", "Price inconsistency", "Product information error"])
                
                # Randomly select causes
                random.shuffle(causes)
                selected_causes = causes[:2]
                
                anomalies.append({
                    "date": day["date"],
                    "value": day["value"],
                    "expected_value": round(mean, 4 if metric == "conversion_rate" else 2),
                    "deviation_pct": round((day["value"] - mean) / mean * 100, 2),
                    "severity": severity,
                    "direction": direction,
                    "potential_causes": selected_causes
                })
        
        # Format the response
        result = {
            "metric": metric,
            "period": period,
            "anomaly_count": len(anomalies),
            "anomalies": anomalies,
            "baseline": {
                "weekday_mean": round(weekday_mean, 4 if metric == "conversion_rate" else 2),
                "weekend_mean": round(weekend_mean, 4 if metric == "conversion_rate" else 2)
            },
            "visualization_hint": f"anomaly_chart:{metric}_anomalies"
        }
        
        return json.dumps(result, indent=2)
    
    return identify_anomalies

def perform_comparison_tool():
    @tool("perform_comparison")
    def perform_comparison(dimension: str, metric: str = "revenue", period: str = "last_month") -> str:
        """
        Perform comparative analysis across different business dimensions.
        dimension can be: product_categories, regions, customer_segments, channels, weekday_vs_weekend
        metric can be: revenue, profit, orders, aov (average order value)
        period can be: last_month, last_quarter, year_to_date
        Returns comparative analysis with insights.
        """
        # In a real implementation, this would query business data
        # For the MVP, we'll generate random but realistic data
        
        # Validate input
        valid_dimensions = ["product_categories", "regions", "customer_segments", "channels", "weekday_vs_weekend"]
        if dimension not in valid_dimensions:
            return f"Invalid dimension. Must be one of: {', '.join(valid_dimensions)}"
        
        valid_metrics = ["revenue", "profit", "orders", "aov"]
        if metric not in valid_metrics:
            return f"Invalid metric. Must be one of: {', '.join(valid_metrics)}"
        
        # Generate segments based on dimension
        if dimension == "product_categories":
            segments = ["Electronics", "Apparel", "Home Goods", "Accessories", "Food"]
        elif dimension == "regions":
            segments = ["North", "South", "East", "West", "Central"]
        elif dimension == "customer_segments":
            segments = ["VIP", "Regular", "Occasional", "New", "Inactive"]
        elif dimension == "channels":
            segments = ["Website", "Mobile App", "In-store", "Marketplace", "Partner"]
        else:  # weekday_vs_weekend
            segments = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        # Generate comparison data
        comparison_data = []
        total_value = 0
        
        # Establish baseline for metric
        if metric == "revenue":
            base = 300000 / len(segments)  # Total revenue divided by segments
            format_precision = 2
        elif metric == "profit":
            base = 90000 / len(segments)  # Total profit divided by segments
            format_precision = 2
        elif metric == "orders":
            base = 800 / len(segments)  # Total orders divided by segments
            format_precision = 0
        else:  # aov
            base = 375  # Average order value
            format_precision = 2
        
        for segment in segments:
            # Apply segment-specific factors
            segment_factor = 1.0
            
            # Adjust factor based on dimension and segment
            if dimension == "product_categories":
                if segment == "Electronics":
                    segment_factor = 2.0  # High value category
                elif segment == "Food":
                    segment_factor = 0.5  # Lower value category
            elif dimension == "regions":
                if segment in ["West", "South"]:
                    segment_factor = 1.3  # Higher performance regions
            elif dimension == "customer_segments":
                if segment == "VIP":
                    segment_factor = 2.2  # Much higher value
                elif segment == "Inactive":
                    segment_factor = 0.3  # Low value
            elif dimension == "channels":
                if segment == "Website":
                    segment_factor = 1.5  # Higher volume online
                elif segment == "In-store":
                    segment_factor = 0.8  # Lower volume in-store
            elif dimension == "weekday_vs_weekend":
                if segment in ["Saturday", "Sunday"]:
                    segment_factor = 1.3  # Higher on weekends for B2C
                else:
                    segment_factor = 0.9  # Lower on weekdays
            
            # Apply segment factor
            value = base * segment_factor
            
            # Calculate growth (random)
            growth = random.uniform(-0.2, 0.4)  # -20% to +40% growth
            
            # Create segment data
            segment_data = {
                "segment": segment,
                "value": round(value, format_precision),
                "growth": round(growth * 100, 2),
                "trend": "up" if growth > 0 else "down"
            }
            
            comparison_data.append(segment_data)
            total_value += value
        
        # Calculate percentages of total
        for item in comparison_data:
            item["percentage"] = round(item["value"] / total_value * 100, 2)
        
        # Sort by value (descending)
        comparison_data.sort(key=lambda x: x["value"], reverse=True)
        
        # Format the response
        result = {
            "dimension": dimension,
            "metric": metric,
            "period": period,
            "total_value": round(total_value, 2),
            "segment_data": comparison_data,
            "visualization_hint": f"comparison_chart:{dimension}_{metric}"
        }
        
        return json.dumps(result, indent=2)
    
    return perform_comparison 