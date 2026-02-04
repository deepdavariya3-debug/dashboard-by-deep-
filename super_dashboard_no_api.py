import streamlit as st
import pandas as pd
import plotly.express as px
from fpdf import FPDF
import datetime

# --- 1. CONFIGURATION (NO API KEY NEEDED) ---
st.set_page_config(page_title="Pro Business Dashboard", page_icon="📊", layout="wide")

# --- 2. PDF GENERATOR FUNCTION ---
def create_pdf(kpi_data, dataframe):
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Business Performance Report", 0, 1, 'C')
    pdf.set_font("Arial", 'I', 10)
    pdf.cell(0, 10, f"Generated on: {datetime.date.today()}", 0, 1, 'C')
    pdf.ln(10)
    
    # Section 1: Key Metrics
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "1. Key Performance Indicators (KPIs):", 0, 1)
    
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 10, f"   - Total Sales: Rs. {kpi_data['sales']:,.2f}", 0, 1)
    pdf.cell(0, 10, f"   - Total Profit: Rs. {kpi_data['profit']:,.2f}", 0, 1)
    pdf.cell(0, 10, f"   - Top Product: {kpi_data['top_product']}", 0, 1)
    pdf.cell(0, 10, f"   - Profit Margin: {kpi_data['margin']}%", 0, 1)
    pdf.ln(5)

    # Section 2: Automated Summary (Logic Based)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "2. Executive Summary:", 0, 1)
    pdf.set_font("Arial", '', 11)
    
    # આ છે આપણું "Logic" (AI વગર વાક્યો બનાવવા)
    summary_text = (
        f"This report analyzes the sales data. The business has generated a total revenue of "
        f"{kpi_data['sales']:,.0f} with a net profit of {kpi_data['profit']:,.0f}. "
        f"The best performing category is '{kpi_data['top_product']}', which contributed significantly to the total sales. "
        f"The overall profit margin stands at {kpi_data['margin']}%. "
        "It is recommended to focus on inventory for the top-performing products to maximize growth."
    )
    
    # ટેક્સ્ટ સાફ કરીને લખો
    clean_text = summary_text.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 8, clean_text)
    
    return pdf.output(dest='S').encode('latin-1')

# --- 3. SIDEBAR (FILTERS) ---
st.sidebar.header("📂 Data Settings")

uploaded_file = st.sidebar.file_uploader("Upload CSV File", type=["csv"])

if uploaded_file is None:
    st.sidebar.warning("Using Demo Data (ફાઈલ અપલોડ કરો)")
    data = pd.DataFrame({
        'Date': pd.date_range(start='1/1/2024', periods=100),
        'Category': ['Electronics', 'Clothing', 'Home', 'Toys'] * 25,
        'Sales': [100, 200, 150, 300] * 25,
        'Profit': [20, 50, 30, 80] * 25,
        'City': ['Mumbai', 'Delhi', 'Surat', 'Rajkot'] * 25
    })
else:
    data = pd.read_csv(uploaded_file)
    if 'Date' in data.columns:
        data['Date'] = pd.to_datetime(data['Date'])

# Filter Logic
if 'Date' in data.columns:
    min_date = data['Date'].min()
    max_date = data['Date'].max()
    st.sidebar.subheader("📅 Date Filter")
    start_date = st.sidebar.date_input("Start Date", min_date)
    end_date = st.sidebar.date_input("End Date", max_date)
    mask = (data['Date'] >= pd.to_datetime(start_date)) & (data['Date'] <= pd.to_datetime(end_date))
    filtered_data = data.loc[mask]
else:
    filtered_data = data

# --- 4. DASHBOARD UI ---
st.title("📊 Auto-Report Dashboard (No API)")
st.markdown("---")

# ગણતરી (Calculations)
total_sales = filtered_data['Sales'].sum()
total_profit = filtered_data['Profit'].sum()
top_product = filtered_data.groupby('Category')['Sales'].sum().idxmax()
margin = round((total_profit / total_sales) * 100, 2) if total_sales > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Sales", f"₹{total_sales:,.0f}")
col2.metric("💸 Profit", f"₹{total_profit:,.0f}")
col3.metric("🏆 Top Item", top_product)
col4.metric("📈 Margin", f"{margin}%")

st.markdown("---")

# Graphs
c1, c2 = st.columns(2)
with c1:
    fig1 = px.bar(filtered_data, x='Category', y='Sales', title="Sales by Category", color='Category')
    st.plotly_chart(fig1, use_container_width=True)
with c2:
    if 'Date' in filtered_data.columns:
        fig2 = px.line(filtered_data, x='Date', y='Sales', title="Sales Trend")
        st.plotly_chart(fig2, use_container_width=True)

# --- 5. PDF DOWNLOAD SECTION ---
st.markdown("---")
st.header("📄 Download Report")

if st.button("Generate PDF Report 🚀"):
    # ડેટા ભેગો કરો
    kpi_dict = {
        'sales': total_sales,
        'profit': total_profit,
        'top_product': top_product,
        'margin': margin
    }
    
    # PDF બનાવો (AI વગર, ડાયરેક્ટ Python થી)
    pdf_bytes = create_pdf(kpi_dict, filtered_data)
    
    st.success("✅ Report Ready! નીચેથી ડાઉનલોડ કરો.")
    
    st.download_button(
        label="📥 Download PDF Now",
        data=pdf_bytes,
        file_name="Monthly_Report.pdf",
        mime="application/pdf"
    )