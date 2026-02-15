"""
Industry 4.0 Fleet Management Dashboard
Advanced Analytics & Managerial Intelligence System
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page Configuration
st.set_page_config(
    page_title="Fleet Control Tower",
    page_icon="🚛",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Professional Styling
st.markdown("""
<style>
    .main {
        background-color: #F8FAFC;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1 {
        color: #2563EB;
        font-weight: 700;
    }
    h2 {
        color: #1E40AF;
        font-weight: 600;
        margin-top: 20px;
    }
    h3 {
        color: #3B82F6;
        font-weight: 500;
    }
    .insight-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
    }
    .alert-box {
        background-color: #FEE2E2;
        border-left: 4px solid #DC2626;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    .success-box {
        background-color: #D1FAE5;
        border-left: 4px solid #10B981;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Load and Cache Data
@st.cache_data
def load_data(file_path):
    """Load and preprocess fleet data"""
    df = pd.read_csv(file_path)
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.to_period('M').astype(str)
    df['Week'] = df['Date'].dt.isocalendar().week
    df['Day_of_Week'] = df['Date'].dt.day_name()
    
    # Calculate KPIs
    df['Fuel_Efficiency'] = df['Distance_KM'] / df['Fuel_Liters_Consumed']
    df['Cost_per_KM'] = (df['Fuel_Cost_INR'] + df['Maintenance_Cost_INR']) / df['Distance_KM']
    df['Utilization_Rate'] = (df['Driving_Hours'] / df['Total_Available_Hours']) * 100
    df['Revenue_per_KM'] = df['Freight_Revenue_INR'] / df['Distance_KM']
    df['Profit_Margin'] = ((df['Freight_Revenue_INR'] - df['Fuel_Cost_INR'] - df['Maintenance_Cost_INR']) / df['Freight_Revenue_INR']) * 100
    df['CO2_per_KM'] = df['CO2_Emission_KG'] / df['Distance_KM']
    df['Idle_Time_Percentage'] = (df['Idle_Time_Hours'] / df['Total_Available_Hours']) * 100
    
    return df

def calculate_executive_metrics(df):
    """Calculate executive-level KPIs"""
    metrics = {
        'total_trucks': df['Truck_ID'].nunique(),
        'total_drivers': df['Driver_ID'].nunique(),
        'total_distance': df['Distance_KM'].sum(),
        'total_revenue': df['Freight_Revenue_INR'].sum(),
        'total_fuel_cost': df['Fuel_Cost_INR'].sum(),
        'total_maintenance_cost': df['Maintenance_Cost_INR'].sum(),
        'avg_utilization': df['Utilization_Rate'].mean(),
        'avg_cost_per_km': df['Cost_per_KM'].mean(),
        'empty_trip_ratio': (df['Empty_Trip'] == 'Yes').sum() / len(df) * 100,
        'high_risk_vehicles': (df['Maintenance_Risk_Score'] > 70).sum(),
        'on_time_delivery_rate': (df['On_Time_Delivery'] == 'Yes').sum() / len(df) * 100,
        'total_co2': df['CO2_Emission_KG'].sum(),
        'avg_profit_margin': df['Profit_Margin'].mean(),
        'route_deviation_rate': (df['Route_Deviation'] == 'Yes').sum() / len(df) * 100
    }
    return metrics

def create_kpi_cards(metrics):
    """Create KPI metric cards"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Active Fleet Size",
            f"{metrics['total_trucks']}",
            delta=f"{metrics['total_drivers']} Drivers"
        )
    
    with col2:
        st.metric(
            "Fleet Utilization",
            f"{metrics['avg_utilization']:.1f}%",
            delta=f"{'🟢 Optimal' if metrics['avg_utilization'] > 70 else '🔴 Low'}"
        )
    
    with col3:
        st.metric(
            "Total Revenue",
            f"₹{metrics['total_revenue']/1e6:.2f}M",
            delta=f"{metrics['avg_profit_margin']:.1f}% Margin"
        )
    
    with col4:
        st.metric(
            "Cost per KM",
            f"₹{metrics['avg_cost_per_km']:.2f}",
            delta=f"{'🟢 Efficient' if metrics['avg_cost_per_km'] < 30 else '🔴 High'}"
        )
    
    with col5:
        st.metric(
            "On-Time Delivery",
            f"{metrics['on_time_delivery_rate']:.1f}%",
            delta=f"{'🟢 Excellent' if metrics['on_time_delivery_rate'] > 85 else '🔴 Poor'}"
        )

def create_advanced_analytics(df):
    """Create advanced analytics visualizations"""
    
    # Revenue & Cost Trend Analysis
    st.subheader("📊 Financial Performance Trends")
    
    financial_trend = df.groupby('Month').agg({
        'Freight_Revenue_INR': 'sum',
        'Fuel_Cost_INR': 'sum',
        'Maintenance_Cost_INR': 'sum',
        'Profit_Margin': 'mean'
    }).reset_index()
    
    financial_trend['Total_Cost'] = financial_trend['Fuel_Cost_INR'] + financial_trend['Maintenance_Cost_INR']
    financial_trend['Net_Profit'] = financial_trend['Freight_Revenue_INR'] - financial_trend['Total_Cost']
    
    fig_financial = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Revenue vs Cost Trend', 'Profit Margin Trend'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    fig_financial.add_trace(
        go.Scatter(x=financial_trend['Month'], y=financial_trend['Freight_Revenue_INR']/1e6,
                  name='Revenue', line=dict(color='#10B981', width=3)),
        row=1, col=1
    )
    
    fig_financial.add_trace(
        go.Scatter(x=financial_trend['Month'], y=financial_trend['Total_Cost']/1e6,
                  name='Total Cost', line=dict(color='#EF4444', width=3)),
        row=1, col=1
    )
    
    fig_financial.add_trace(
        go.Scatter(x=financial_trend['Month'], y=financial_trend['Profit_Margin'],
                  name='Profit Margin %', fill='tozeroy',
                  line=dict(color='#8B5CF6', width=3)),
        row=1, col=2
    )
    
    fig_financial.update_xaxes(title_text="Month", row=1, col=1)
    fig_financial.update_xaxes(title_text="Month", row=1, col=2)
    fig_financial.update_yaxes(title_text="Amount (₹ Millions)", row=1, col=1)
    fig_financial.update_yaxes(title_text="Profit Margin (%)", row=1, col=2)
    
    fig_financial.update_layout(height=400, showlegend=True, hovermode='x unified')
    st.plotly_chart(fig_financial, use_container_width=True)
    
    # Operational Efficiency Analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⚡ Fleet Utilization Analysis")
        
        utilization_data = df.groupby('Truck_ID').agg({
            'Utilization_Rate': 'mean',
            'Distance_KM': 'sum',
            'Freight_Revenue_INR': 'sum'
        }).reset_index()
        
        utilization_data['Performance_Category'] = pd.cut(
            utilization_data['Utilization_Rate'],
            bins=[0, 50, 70, 90, 100],
            labels=['Low', 'Medium', 'High', 'Excellent']
        )
        
        fig_util = px.histogram(
            utilization_data,
            x='Utilization_Rate',
            nbins=20,
            color='Performance_Category',
            color_discrete_map={
                'Low': '#EF4444',
                'Medium': '#F59E0B',
                'High': '#10B981',
                'Excellent': '#3B82F6'
            },
            title='Fleet Utilization Distribution'
        )
        
        fig_util.update_layout(height=350, showlegend=True)
        st.plotly_chart(fig_util, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Top Performing Trucks")
        
        top_trucks = df.groupby('Truck_ID').agg({
            'Freight_Revenue_INR': 'sum',
            'Distance_KM': 'sum',
            'Profit_Margin': 'mean',
            'Utilization_Rate': 'mean'
        }).reset_index()
        
        top_trucks = top_trucks.nlargest(10, 'Freight_Revenue_INR')
        
        fig_top = go.Figure(data=[
            go.Bar(
                x=top_trucks['Truck_ID'],
                y=top_trucks['Freight_Revenue_INR']/1e3,
                marker=dict(
                    color=top_trucks['Profit_Margin'],
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Profit<br>Margin %")
                ),
                text=top_trucks['Freight_Revenue_INR']/1e3,
                texttemplate='₹%{text:.0f}K',
                textposition='outside'
            )
        ])
        
        fig_top.update_layout(
            title='Top 10 Revenue Generating Trucks',
            xaxis_title='Truck ID',
            yaxis_title='Revenue (₹ Thousands)',
            height=350
        )
        
        st.plotly_chart(fig_top, use_container_width=True)

def create_risk_analysis(df):
    """Risk and maintenance analysis"""
    st.subheader("⚠️ Risk & Maintenance Intelligence")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk Score Distribution
        risk_bins = pd.cut(df['Maintenance_Risk_Score'], 
                          bins=[0, 30, 50, 70, 100],
                          labels=['Low', 'Medium', 'High', 'Critical'])
        
        risk_counts = risk_bins.value_counts().sort_index()
        
        fig_risk = go.Figure(data=[
            go.Pie(
                labels=risk_counts.index,
                values=risk_counts.values,
                marker=dict(colors=['#10B981', '#F59E0B', '#EF4444', '#991B1B']),
                hole=0.4,
                textinfo='label+percent+value',
                textposition='outside'
            )
        ])
        
        fig_risk.update_layout(
            title='Maintenance Risk Distribution',
            height=400
        )
        
        st.plotly_chart(fig_risk, use_container_width=True)
    
    with col2:
        # High Risk Vehicles Detail
        high_risk_vehicles = df[df['Maintenance_Risk_Score'] > 70].groupby('Truck_ID').agg({
            'Maintenance_Risk_Score': 'mean',
            'Maintenance_Cost_INR': 'sum',
            'Distance_KM': 'sum'
        }).reset_index()
        
        high_risk_vehicles = high_risk_vehicles.nlargest(10, 'Maintenance_Risk_Score')
        
        fig_high_risk = go.Figure(data=[
            go.Bar(
                y=high_risk_vehicles['Truck_ID'],
                x=high_risk_vehicles['Maintenance_Risk_Score'],
                orientation='h',
                marker=dict(
                    color=high_risk_vehicles['Maintenance_Risk_Score'],
                    colorscale='Reds',
                    showscale=False
                ),
                text=high_risk_vehicles['Maintenance_Risk_Score'],
                texttemplate='%{text:.0f}',
                textposition='outside'
            )
        ])
        
        fig_high_risk.update_layout(
            title='Top 10 High-Risk Vehicles (Immediate Attention Required)',
            xaxis_title='Risk Score',
            yaxis_title='Truck ID',
            height=400
        )
        
        st.plotly_chart(fig_high_risk, use_container_width=True)

def create_route_analysis(df):
    """Route and geographic analysis"""
    st.subheader("🗺️ Route & Geographic Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # State-wise Performance
        state_perf = df.groupby('State').agg({
            'Freight_Revenue_INR': 'sum',
            'Distance_KM': 'sum',
            'Utilization_Rate': 'mean',
            'CO2_Emission_KG': 'sum'
        }).reset_index()
        
        state_perf = state_perf.nlargest(10, 'Freight_Revenue_INR')
        
        fig_state = px.bar(
            state_perf,
            x='State',
            y='Freight_Revenue_INR',
            color='Utilization_Rate',
            color_continuous_scale='Blues',
            title='Top 10 States by Revenue',
            labels={'Freight_Revenue_INR': 'Revenue (₹)', 'Utilization_Rate': 'Utilization %'}
        )
        
        fig_state.update_layout(height=400)
        st.plotly_chart(fig_state, use_container_width=True)
    
    with col2:
        # Route Performance
        route_perf = df.groupby('Route_ID').agg({
            'Freight_Revenue_INR': 'sum',
            'Distance_KM': 'mean',
            'On_Time_Delivery': lambda x: (x == 'Yes').sum() / len(x) * 100,
            'Route_Deviation': lambda x: (x == 'Yes').sum() / len(x) * 100
        }).reset_index()
        
        route_perf = route_perf.nlargest(15, 'Freight_Revenue_INR')
        
        fig_route = go.Figure()
        
        fig_route.add_trace(go.Scatter(
            x=route_perf['On_Time_Delivery'],
            y=route_perf['Freight_Revenue_INR']/1e3,
            mode='markers',
            marker=dict(
                size=route_perf['Distance_KM']/20,
                color=route_perf['Route_Deviation'],
                colorscale='RdYlGn_r',
                showscale=True,
                colorbar=dict(title="Deviation<br>Rate %"),
                line=dict(width=1, color='white')
            ),
            text=route_perf['Route_ID'],
            hovertemplate='<b>%{text}</b><br>On-Time: %{x:.1f}%<br>Revenue: ₹%{y:.0f}K<extra></extra>'
        ))
        
        fig_route.update_layout(
            title='Route Performance Matrix (Size = Distance)',
            xaxis_title='On-Time Delivery %',
            yaxis_title='Revenue (₹ Thousands)',
            height=400
        )
        
        st.plotly_chart(fig_route, use_container_width=True)

def create_sustainability_analysis(df):
    """Environmental impact analysis"""
    st.subheader("🌱 Sustainability & Environmental Impact")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # CO2 Emissions Trend
        co2_trend = df.groupby('Month').agg({
            'CO2_Emission_KG': 'sum',
            'Distance_KM': 'sum',
            'Fuel_Liters_Consumed': 'sum'
        }).reset_index()
        
        co2_trend['CO2_per_KM'] = co2_trend['CO2_Emission_KG'] / co2_trend['Distance_KM']
        
        fig_co2 = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig_co2.add_trace(
            go.Bar(x=co2_trend['Month'], y=co2_trend['CO2_Emission_KG']/1000,
                  name='Total CO₂ (Tonnes)', marker_color='#DC2626'),
            secondary_y=False
        )
        
        fig_co2.add_trace(
            go.Scatter(x=co2_trend['Month'], y=co2_trend['CO2_per_KM'],
                      name='CO₂ per KM', line=dict(color='#10B981', width=3),
                      mode='lines+markers'),
            secondary_y=True
        )
        
        fig_co2.update_layout(
            title='CO₂ Emissions Trend',
            height=350
        )
        
        fig_co2.update_xaxes(title_text="Month")
        fig_co2.update_yaxes(title_text="Total CO₂ (Tonnes)", secondary_y=False)
        fig_co2.update_yaxes(title_text="CO₂ per KM (kg)", secondary_y=True)
        
        st.plotly_chart(fig_co2, use_container_width=True)
    
    with col2:
        # Fuel Efficiency Analysis
        fuel_eff = df.groupby('Truck_ID')['Fuel_Efficiency'].mean().reset_index()
        fuel_eff = fuel_eff.nlargest(15, 'Fuel_Efficiency')
        
        fig_fuel = px.bar(
            fuel_eff,
            x='Truck_ID',
            y='Fuel_Efficiency',
            color='Fuel_Efficiency',
            color_continuous_scale='Greens',
            title='Top 15 Fuel Efficient Trucks (KM per Liter)',
            labels={'Fuel_Efficiency': 'KM/Liter'}
        )
        
        fig_fuel.update_layout(height=350, showlegend=False)
        st.plotly_chart(fig_fuel, use_container_width=True)

def create_driver_analysis(df):
    """Driver performance analysis"""
    st.subheader("👤 Driver Performance Analytics")
    
    driver_perf = df.groupby('Driver_ID').agg({
        'Distance_KM': 'sum',
        'Freight_Revenue_INR': 'sum',
        'On_Time_Delivery': lambda x: (x == 'Yes').sum() / len(x) * 100,
        'Fuel_Efficiency': 'mean',
        'Idle_Time_Percentage': 'mean',
        'Maintenance_Risk_Score': 'mean',
        'Truck_ID': 'count'
    }).reset_index()
    
    driver_perf.columns = ['Driver_ID', 'Total_Distance', 'Total_Revenue', 
                           'On_Time_Rate', 'Avg_Fuel_Eff', 'Avg_Idle_Time',
                           'Avg_Risk_Score', 'Total_Trips']
    
    driver_perf['Performance_Score'] = (
        (driver_perf['On_Time_Rate'] * 0.3) +
        (driver_perf['Avg_Fuel_Eff'] * 0.3) +
        ((100 - driver_perf['Avg_Idle_Time']) * 0.2) +
        ((100 - driver_perf['Avg_Risk_Score']) * 0.2)
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top Drivers
        top_drivers = driver_perf.nlargest(10, 'Performance_Score')
        
        fig_top_drivers = go.Figure(data=[
            go.Bar(
                y=top_drivers['Driver_ID'],
                x=top_drivers['Performance_Score'],
                orientation='h',
                marker=dict(
                    color=top_drivers['Performance_Score'],
                    colorscale='Viridis',
                    showscale=False
                ),
                text=top_drivers['Performance_Score'],
                texttemplate='%{text:.1f}',
                textposition='outside'
            )
        ])
        
        fig_top_drivers.update_layout(
            title='Top 10 Performing Drivers',
            xaxis_title='Performance Score',
            yaxis_title='Driver ID',
            height=400
        )
        
        st.plotly_chart(fig_top_drivers, use_container_width=True)
    
    with col2:
        # Driver Efficiency Matrix
        fig_matrix = px.scatter(
            driver_perf,
            x='On_Time_Rate',
            y='Avg_Fuel_Eff',
            size='Total_Revenue',
            color='Performance_Score',
            color_continuous_scale='RdYlGn',
            hover_data=['Driver_ID', 'Total_Trips'],
            title='Driver Efficiency Matrix (Size = Revenue)',
            labels={'On_Time_Rate': 'On-Time Delivery %', 
                   'Avg_Fuel_Eff': 'Fuel Efficiency (KM/L)',
                   'Performance_Score': 'Score'}
        )
        
        fig_matrix.update_layout(height=400)
        st.plotly_chart(fig_matrix, use_container_width=True)

def generate_insights(df, metrics):
    """Generate AI-powered managerial insights"""
    st.subheader("🧠 AI-Powered Strategic Insights")
    
    insights = []
    
    # Financial Insights
    if metrics['avg_profit_margin'] < 20:
        insights.append({
            'type': 'alert',
            'title': '⚠️ Low Profit Margin Alert',
            'message': f"Current profit margin is {metrics['avg_profit_margin']:.1f}%, which is below the industry benchmark of 20%. Consider optimizing fuel costs and negotiating better freight rates."
        })
    else:
        insights.append({
            'type': 'success',
            'title': '✅ Healthy Profit Margins',
            'message': f"Profit margin of {metrics['avg_profit_margin']:.1f}% is above industry standards. Maintain current operational efficiency."
        })
    
    # Utilization Insights
    if metrics['avg_utilization'] < 70:
        insights.append({
            'type': 'alert',
            'title': '⚠️ Low Fleet Utilization',
            'message': f"Fleet utilization is at {metrics['avg_utilization']:.1f}%. Consider route optimization and better load planning to improve asset utilization."
        })
    
    # Empty Trips
    if metrics['empty_trip_ratio'] > 15:
        insights.append({
            'type': 'alert',
            'title': '⚠️ High Empty Trip Ratio',
            'message': f"Empty trip ratio is {metrics['empty_trip_ratio']:.1f}%. Implement backhaul optimization to reduce empty miles and increase profitability."
        })
    
    # Maintenance Risk
    if metrics['high_risk_vehicles'] > 0:
        insights.append({
            'type': 'alert',
            'title': '🔧 Maintenance Priority',
            'message': f"{metrics['high_risk_vehicles']} vehicles have high maintenance risk scores (>70). Schedule immediate preventive maintenance to avoid breakdowns."
        })
    
    # On-Time Delivery
    if metrics['on_time_delivery_rate'] > 90:
        insights.append({
            'type': 'success',
            'title': '🎯 Excellent Delivery Performance',
            'message': f"On-time delivery rate of {metrics['on_time_delivery_rate']:.1f}% exceeds industry standards. Strong customer satisfaction indicator."
        })
    
    # Cost Efficiency
    top_cost_routes = df.groupby('Route_ID')['Cost_per_KM'].mean().nlargest(5)
    if len(top_cost_routes) > 0:
        insights.append({
            'type': 'insight',
            'title': '💡 Cost Optimization Opportunity',
            'message': f"Routes {', '.join(top_cost_routes.index[:3].tolist())} have the highest cost per KM. Analyze these routes for fuel efficiency improvements."
        })
    
    # Environmental
    co2_intensity = metrics['total_co2'] / metrics['total_distance']
    insights.append({
        'type': 'insight',
        'title': '🌱 Carbon Footprint',
        'message': f"Current CO₂ intensity is {co2_intensity:.2f} kg/km. Consider investing in fuel-efficient vehicles and route optimization for sustainability."
    })
    
    # Display Insights
    for insight in insights:
        if insight['type'] == 'alert':
            st.markdown(f"""
            <div class="alert-box">
                <h4>{insight['title']}</h4>
                <p>{insight['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        elif insight['type'] == 'success':
            st.markdown(f"""
            <div class="success-box">
                <h4>{insight['title']}</h4>
                <p>{insight['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info(f"**{insight['title']}**\n\n{insight['message']}")

def create_predictive_analytics(df):
    """Predictive analytics and forecasting"""
    st.subheader("🔮 Predictive Analytics & Forecasting")
    
    # Revenue Forecast (Simple Moving Average)
    monthly_revenue = df.groupby('Month')['Freight_Revenue_INR'].sum().reset_index()
    monthly_revenue['MA_3'] = monthly_revenue['Freight_Revenue_INR'].rolling(window=3).mean()
    
    # Predict next 3 months
    last_ma = monthly_revenue['MA_3'].iloc[-1]
    future_months = pd.date_range(
        start=pd.to_datetime(monthly_revenue['Month'].iloc[-1]) + pd.DateOffset(months=1),
        periods=3,
        freq='M'
    ).strftime('%Y-%m')
    
    forecast_df = pd.DataFrame({
        'Month': list(monthly_revenue['Month']) + list(future_months),
        'Revenue': list(monthly_revenue['Freight_Revenue_INR']) + [last_ma]*3,
        'Type': ['Actual']*len(monthly_revenue) + ['Forecast']*3
    })
    
    fig_forecast = go.Figure()
    
    fig_forecast.add_trace(go.Scatter(
        x=forecast_df[forecast_df['Type']=='Actual']['Month'],
        y=forecast_df[forecast_df['Type']=='Actual']['Revenue']/1e6,
        mode='lines+markers',
        name='Actual Revenue',
        line=dict(color='#3B82F6', width=3)
    ))
    
    fig_forecast.add_trace(go.Scatter(
        x=forecast_df[forecast_df['Type']=='Forecast']['Month'],
        y=forecast_df[forecast_df['Type']=='Forecast']['Revenue']/1e6,
        mode='lines+markers',
        name='Forecasted Revenue',
        line=dict(color='#10B981', width=3, dash='dash')
    ))
    
    fig_forecast.update_layout(
        title='Revenue Forecast (Next 3 Months)',
        xaxis_title='Month',
        yaxis_title='Revenue (₹ Millions)',
        height=400,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_forecast, use_container_width=True)

def export_reports(df, metrics):
    """Export functionality for reports"""
    st.subheader("📥 Export Reports & Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Executive Summary CSV
        summary_data = pd.DataFrame([metrics])
        csv_summary = summary_data.to_csv(index=False)
        st.download_button(
            label="📊 Download Executive Summary",
            data=csv_summary,
            file_name="executive_summary.csv",
            mime="text/csv"
        )
    
    with col2:
        # Fleet Performance Report
        fleet_report = df.groupby('Truck_ID').agg({
            'Distance_KM': 'sum',
            'Freight_Revenue_INR': 'sum',
            'Utilization_Rate': 'mean',
            'Fuel_Efficiency': 'mean',
            'Maintenance_Risk_Score': 'mean',
            'On_Time_Delivery': lambda x: (x == 'Yes').sum() / len(x) * 100
        }).reset_index()
        
        csv_fleet = fleet_report.to_csv(index=False)
        st.download_button(
            label="🚛 Download Fleet Report",
            data=csv_fleet,
            file_name="fleet_performance_report.csv",
            mime="text/csv"
        )
    
    with col3:
        # Route Analysis Report
        route_report = df.groupby('Route_ID').agg({
            'Distance_KM': ['sum', 'mean'],
            'Freight_Revenue_INR': 'sum',
            'On_Time_Delivery': lambda x: (x == 'Yes').sum() / len(x) * 100,
            'Cost_per_KM': 'mean'
        }).reset_index()
        
        csv_route = route_report.to_csv(index=False)
        st.download_button(
            label="🗺️ Download Route Analysis",
            data=csv_route,
            file_name="route_analysis_report.csv",
            mime="text/csv"
        )

# Main Application
def main():
    # Header
    st.title("🚛 Industry 4.0 Fleet Control Tower")
    st.markdown("### Advanced Analytics & Managerial Intelligence Platform")
    
    # Sidebar
    st.sidebar.header("⚙️ Control Panel")
    
    # File Upload or Default
    uploaded_file = st.sidebar.file_uploader("Upload Fleet Data CSV", type=['csv'])
    
    if uploaded_file is not None:
        df = load_data(uploaded_file)
    else:
        # Use default dataset
        try:
            df = load_data('/mnt/user-data/uploads/Industry_4_0_Fleet_Dashboard_Dataset.csv')
            st.sidebar.success("✅ Using default dataset")
        except:
            st.error("Please upload a CSV file to continue")
            return
    
    # Date Range Filter
    st.sidebar.subheader("📅 Date Range")
    min_date = df['Date'].min().date()
    max_date = df['Date'].max().date()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        df = df[(df['Date'].dt.date >= date_range[0]) & (df['Date'].dt.date <= date_range[1])]
    
    # State Filter
    st.sidebar.subheader("🗺️ Geographic Filter")
    states = ['All'] + sorted(df['State'].unique().tolist())
    selected_state = st.sidebar.selectbox("Select State", states)
    
    if selected_state != 'All':
        df = df[df['State'] == selected_state]
    
    # Truck Filter
    st.sidebar.subheader("🚛 Fleet Filter")
    trucks = ['All'] + sorted(df['Truck_ID'].unique().tolist())
    selected_truck = st.sidebar.selectbox("Select Truck", trucks)
    
    if selected_truck != 'All':
        df = df[df['Truck_ID'] == selected_truck]
    
    # Calculate Metrics
    metrics = calculate_executive_metrics(df)
    
    # Display KPIs
    st.markdown("---")
    create_kpi_cards(metrics)
    
    # Create Tabs for Different Sections
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📊 Financial Analytics",
        "⚡ Operations",
        "⚠️ Risk & Maintenance",
        "🗺️ Routes & Geography",
        "🌱 Sustainability",
        "👤 Driver Performance",
        "🔮 Predictive Analytics"
    ])
    
    with tab1:
        create_advanced_analytics(df)
    
    with tab2:
        create_advanced_analytics(df)
    
    with tab3:
        create_risk_analysis(df)
    
    with tab4:
        create_route_analysis(df)
    
    with tab5:
        create_sustainability_analysis(df)
    
    with tab6:
        create_driver_analysis(df)
    
    with tab7:
        create_predictive_analytics(df)
    
    # Strategic Insights
    st.markdown("---")
    generate_insights(df, metrics)
    
    # Export Section
    st.markdown("---")
    export_reports(df, metrics)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #64748B; padding: 20px;'>
        <p><strong>Industry 4.0 Fleet Control Tower</strong> | Powered by Advanced Analytics</p>
        <p>Real-time Fleet Intelligence • Predictive Insights • Data-Driven Decisions</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
