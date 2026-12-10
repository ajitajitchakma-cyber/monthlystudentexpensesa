import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Page config
st.set_page_config(page_title="Student Expenses Dashboard", layout="wide")

# Load Data
@st.cache_data
def load_data():
    file_path = "University Students Monthly Expenses.csv"
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()
    df = df.drop_duplicates()
    
    categorical_columns = ['Gender', 'Study_year', 'Living', 'Scholarship', 'Part_time_job', 'Transporting', 'Smoking', 'Drinks']
    for col in categorical_columns:
        df[col] = df[col].astype(str).str.strip()
        
    numeric_columns = ['Age', 'Games_&_Hobbies', 'Cosmetics_&_Self-care', 'Monthly_Subscription', 'Monthly_expenses_$']
    for col in numeric_columns:
        df[col] = df[col].astype(str).str.replace(r'[$,]', '', regex=True).str.strip()
        df[col] = pd.to_numeric(df[col], errors='coerce')
        df[col] = df[col].fillna(df[col].median())
    for col in categorical_columns:
        if df[col].notna().any():
            df[col] = df[col].fillna(df[col].mode()[0])
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}. Please make sure Google Drive is mounted and the file path is correct.")
    st.stop()

# Title and Description
st.title("🎓 University Students Monthly Expenses Dashboard")
st.markdown("An interactive playground to analyze survey results on student lifestyle choices and spending habits.")

# Sidebar Filters
st.sidebar.header("Filter the Dataset")
gender_filter = st.sidebar.multiselect("Select Gender:", options=df["Gender"].unique(), default=df["Gender"].unique())
study_year_filter = st.sidebar.multiselect("Select Study Year:", options=df["Study_year"].unique(), default=df["Study_year"].unique())
scholarship_filter = st.sidebar.multiselect("Select Scholarship Status:", options=df["Scholarship"].unique(), default=df["Scholarship"].unique())

# Filter dataframe
filtered_df = df[
    (df["Gender"].isin(gender_filter)) &
    (df["Study_year"].isin(study_year_filter)) &
    (df["Scholarship"].isin(scholarship_filter))
]

# KPI metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Respondents", len(filtered_df))
with col2:
    st.metric("Average Monthly Expense", f"${filtered_df['Monthly_expenses_$'].mean():.2f}")
with col3:
    st.metric("Avg Hobbies Spending", f"${filtered_df['Games_&_Hobbies'].mean():.2f}")
with col4:
    st.metric("Avg Subscriptions", f"${filtered_df['Monthly_Subscription'].mean():.2f}")

st.markdown("---")

# Row 1 layout
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("Distribution of Monthly Expenses")
    fig_hist = px.histogram(
        filtered_df, 
        x="Monthly_expenses_$", 
        nbins=20, 
       
        labels={"Monthly_expenses_$": "Monthly Expense ($)"},
        color_discrete_sequence=["#636EFA"]
    )
    st.plotly_chart(fig_hist, use_container_width=True)

with row1_col2:
    st.subheader("Average Spending across Categories")
    spending_cols = ['Games_&_Hobbies', 'Cosmetics_&_Self-care', 'Monthly_Subscription']
    spending_summary = filtered_df[spending_cols].mean().reset_index()
    spending_summary.columns = ['Category', 'Average Spending']
    fig_bar = px.bar(
        spending_summary, 
        x='Category', 
        y='Average Spending', 
        color='Category', 
        text_auto='.2f'
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# Row 2 layout
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("Expenses by Study Year & Part-Time Job Status")
    fig_box = px.box(
        filtered_df, 
        x="Study_year", 
        y="Monthly_expenses_$", 
        color="Part_time_job",
        labels={"Monthly_expenses_$": "Expenses ($)"}
    )
    st.plotly_chart(fig_box, use_container_width=True)

with row2_col2:
    st.subheader("Correlation Heatmap of Financial Variables")
    corr = filtered_df[["Age", "Games_&_Hobbies", "Cosmetics_&_Self-care", "Monthly_Subscription", "Monthly_expenses_$"]].corr()
    fig_heat = px.imshow(
        corr, 
        text_auto=".2f", 
        aspect="auto", 
        color_continuous_scale="RdBu_r"
    )
    st.plotly_chart(fig_heat, use_container_width=True)

st.subheader("Raw Filtered Dataset")
st.dataframe(filtered_df, use_container_width=True)
