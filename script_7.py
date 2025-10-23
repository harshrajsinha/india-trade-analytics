
# Create Streamlit Dashboard Template (Main App)

streamlit_app = '''"""
India Trade Analytics Dashboard
Interactive dashboard for analyzing India's domestic and international trade
Built with Streamlit and Plotly
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# Page configuration
st.set_page_config(
    page_title="India Trade Analytics",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 48px;
        font-weight: bold;
        color: #FF6B35;
        text-align: center;
        padding: 20px 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 10px 20px;
        background-color: #f0f2f6;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


# Load data with caching
@st.cache_data(ttl=3600)
def load_trade_data():
    """Load trade data from CSV files"""
    try:
        # In production, load from database
        exports_df = pd.read_csv('data/exports.csv', parse_dates=['date'])
        imports_df = pd.read_csv('data/imports.csv', parse_dates=['date'])
        commodities_df = pd.read_csv('data/commodities.csv')
        countries_df = pd.read_csv('data/countries.csv')
        
        return exports_df, imports_df, commodities_df, countries_df
    except FileNotFoundError:
        # Generate sample data for demonstration
        return generate_sample_data()


@st.cache_data
def generate_sample_data():
    """Generate sample data for demonstration"""
    np.random.seed(42)
    dates = pd.date_range(start='2020-01-01', end='2025-10-01', freq='M')
    
    # Sample export data
    exports_df = pd.DataFrame({
        'date': dates,
        'value_usd': np.random.uniform(30, 50, len(dates)) * 1000,
        'growth_yoy': np.random.uniform(-5, 15, len(dates))
    })
    
    # Sample import data
    imports_df = pd.DataFrame({
        'date': dates,
        'value_usd': np.random.uniform(40, 60, len(dates)) * 1000,
        'growth_yoy': np.random.uniform(-3, 12, len(dates))
    })
    
    # Sample commodity data
    commodities = ['Petroleum', 'Electronics', 'Textiles', 'Pharmaceuticals', 'Automobiles']
    commodities_df = pd.DataFrame({
        'commodity': commodities,
        'export_value': np.random.uniform(5000, 15000, len(commodities)),
        'import_value': np.random.uniform(3000, 12000, len(commodities))
    })
    
    # Sample country data
    countries = ['USA', 'China', 'UAE', 'Germany', 'UK', 'Singapore', 'Japan', 'Netherlands', 'Bangladesh', 'Saudi Arabia']
    countries_df = pd.DataFrame({
        'country': countries,
        'export_value': np.random.uniform(2000, 8000, len(countries)),
        'import_value': np.random.uniform(1500, 9000, len(countries))
    })
    
    return exports_df, imports_df, commodities_df, countries_df


def create_kpi_cards(exports_df, imports_df):
    """Create KPI metric cards"""
    col1, col2, col3, col4 = st.columns(4)
    
    # Get latest values
    latest_export = exports_df['value_usd'].iloc[-1] / 1000  # Convert to billions
    latest_import = imports_df['value_usd'].iloc[-1] / 1000
    trade_balance = latest_export - latest_import
    export_growth = exports_df['growth_yoy'].iloc[-1]
    
    with col1:
        st.metric(
            label="💰 Total Exports",
            value=f"${latest_export:.2f}B",
            delta=f"{export_growth:.1f}% YoY"
        )
    
    with col2:
        st.metric(
            label="📦 Total Imports",
            value=f"${latest_import:.2f}B",
            delta=f"{imports_df['growth_yoy'].iloc[-1]:.1f}% YoY"
        )
    
    with col3:
        st.metric(
            label="⚖️ Trade Balance",
            value=f"${trade_balance:.2f}B",
            delta=f"{'Surplus' if trade_balance > 0 else 'Deficit'}"
        )
    
    with col4:
        total_trade = latest_export + latest_import
        st.metric(
            label="🌍 Total Trade",
            value=f"${total_trade:.2f}B",
            delta=f"{((latest_export + latest_import) / 2):.1f}% Avg Growth"
        )


def plot_trade_trend(exports_df, imports_df):
    """Plot trade trend over time"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=exports_df['date'],
        y=exports_df['value_usd'] / 1000,
        name='Exports',
        line=dict(color='#2ecc71', width=3),
        fill='tonexty'
    ))
    
    fig.add_trace(go.Scatter(
        x=imports_df['date'],
        y=imports_df['value_usd'] / 1000,
        name='Imports',
        line=dict(color='#e74c3c', width=3),
        fill='tozeroy'
    ))
    
    fig.update_layout(
        title="India's Trade Trend (USD Billions)",
        xaxis_title="Date",
        yaxis_title="Trade Value (USD Billions)",
        hovermode='x unified',
        height=400,
        template='plotly_white'
    )
    
    return fig


def plot_top_commodities(commodities_df):
    """Plot top export commodities"""
    commodities_sorted = commodities_df.nlargest(10, 'export_value')
    
    fig = px.bar(
        commodities_sorted,
        x='export_value',
        y='commodity',
        orientation='h',
        title='Top 10 Export Commodities',
        labels={'export_value': 'Export Value (USD Million)', 'commodity': 'Commodity'},
        color='export_value',
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(height=400, template='plotly_white')
    return fig


def plot_top_countries(countries_df):
    """Plot top trading partners"""
    countries_df['total_trade'] = countries_df['export_value'] + countries_df['import_value']
    countries_sorted = countries_df.nlargest(10, 'total_trade')
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=countries_sorted['country'],
        x=countries_sorted['export_value'],
        name='Exports',
        orientation='h',
        marker=dict(color='#3498db')
    ))
    
    fig.add_trace(go.Bar(
        y=countries_sorted['country'],
        x=countries_sorted['import_value'],
        name='Imports',
        orientation='h',
        marker=dict(color='#e67e22')
    ))
    
    fig.update_layout(
        title='Top 10 Trading Partners',
        barmode='group',
        xaxis_title='Trade Value (USD Million)',
        yaxis_title='Country',
        height=400,
        template='plotly_white'
    )
    
    return fig


def plot_trade_balance_by_country(countries_df):
    """Plot trade balance by country"""
    countries_df['trade_balance'] = countries_df['export_value'] - countries_df['import_value']
    countries_sorted = countries_df.nlargest(15, 'trade_balance', keep='all').sort_values('trade_balance')
    
    colors = ['red' if x < 0 else 'green' for x in countries_sorted['trade_balance']]
    
    fig = go.Figure(go.Bar(
        y=countries_sorted['country'],
        x=countries_sorted['trade_balance'],
        orientation='h',
        marker=dict(color=colors)
    ))
    
    fig.update_layout(
        title='Trade Balance by Country (Surplus/Deficit)',
        xaxis_title='Trade Balance (USD Million)',
        yaxis_title='Country',
        height=500,
        template='plotly_white'
    )
    
    return fig


# Main App
def main():
    # Header
    st.markdown('<h1 class="main-header">🌏 India Trade Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Load data
    with st.spinner('Loading trade data...'):
        exports_df, imports_df, commodities_df, countries_df = load_trade_data()
    
    # Sidebar filters
    st.sidebar.header("📊 Dashboard Filters")
    
    # Date range filter
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(exports_df['date'].min(), exports_df['date'].max()),
        min_value=exports_df['date'].min(),
        max_value=exports_df['date'].max()
    )
    
    # Currency toggle
    currency = st.sidebar.radio("Currency", ["USD", "INR"])
    
    # Trade type toggle
    trade_type = st.sidebar.selectbox("Trade Type", ["Both", "Exports Only", "Imports Only"])
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"**Data Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    st.sidebar.markdown("**Data Sources:**\\n- NIRYAT Portal\\n- TradeStat\\n- IBEF\\n- ODOP\\n- Indian Trade Portal")
    
    # KPI Cards
    create_kpi_cards(exports_df, imports_df)
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "📦 Commodities", "🌍 Countries", "📊 Advanced Analytics"])
    
    with tab1:
        st.subheader("Trade Trend Analysis")
        st.plotly_chart(plot_trade_trend(exports_df, imports_df), use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(plot_top_commodities(commodities_df), use_container_width=True)
        
        with col2:
            st.plotly_chart(plot_top_countries(countries_df), use_container_width=True)
    
    with tab2:
        st.subheader("Commodity Analysis")
        
        # Commodity selector
        selected_commodity = st.selectbox("Select Commodity", commodities_df['commodity'].unique())
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Export Value", f"${commodities_df[commodities_df['commodity']==selected_commodity]['export_value'].iloc[0]:.0f}M")
        
        with col2:
            st.metric("Import Value", f"${commodities_df[commodities_df['commodity']==selected_commodity]['import_value'].iloc[0]:.0f}M")
        
        st.plotly_chart(plot_top_commodities(commodities_df), use_container_width=True)
    
    with tab3:
        st.subheader("Country & Regional Analysis")
        
        # Country selector
        selected_countries = st.multiselect(
            "Select Countries to Compare",
            countries_df['country'].unique(),
            default=countries_df.nlargest(5, 'export_value')['country'].tolist()
        )
        
        st.plotly_chart(plot_trade_balance_by_country(countries_df), use_container_width=True)
    
    with tab4:
        st.subheader("Advanced Analytics")
        st.info("🚀 Coming Soon: Forecasting, Anomaly Detection, and Predictive Insights")
        
        # Placeholder for advanced analytics
        st.write("**Planned Features:**")
        st.write("- Export Forecasting (6-month ahead)")
        st.write("- Anomaly Detection in Trade Patterns")
        st.write("- Market Diversification Analysis")
        st.write("- FTA Opportunity Identification")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #888;'>"
        "India Trade Analytics Dashboard | Built with Streamlit & Plotly | "
        f"© {datetime.now().year}"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
'''

# Save Streamlit app
with open('streamlit_app.py', 'w') as f:
    f.write(streamlit_app)

print("Created: streamlit_app.py")
