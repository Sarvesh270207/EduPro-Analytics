
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Transaction Analytics | EduPro",
    page_icon="💳",
    layout="wide"
)

# ==========================================
# 2. LOAD DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "dashboard_data" / "integrated_dashboard_data.csv"


@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)


try:
    df = load_data()

except FileNotFoundError:
    st.error("Dashboard data file not found. Please check your dashboard_data folder.")
    st.stop()


# ==========================================
# 3. PREPARE TRANSACTION DATA
# ==========================================

df["TransactionDate"] = pd.to_datetime(
    df["TransactionDate"],
    errors="coerce"
)

# Keep valid transaction dates for date-based analysis
df = df.dropna(subset=["TransactionDate"]).copy()

if df.empty:
    st.warning("No valid transaction records are available.")
    st.stop()


# ==========================================
# 4. PAGE TITLE
# ==========================================

st.title("Transaction Analytics")

st.markdown(
    "Explore transaction volume, transaction amounts, "
    "payment methods and instructor-wise activity."
)

st.divider()


# ==========================================
# 5. SIDEBAR FILTERS
# ==========================================

st.sidebar.subheader("Transaction Controls")

min_date = df["TransactionDate"].min().date()
max_date = df["TransactionDate"].max().date()

payment_options = sorted(
    df["PaymentMethod"].dropna().unique().tolist()
)

with st.sidebar.expander("Transaction Filter Options", expanded=False):

    date_range = st.date_input(
        "Select Transaction Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    selected_payments = st.multiselect(
        "Payment Method",
        options=payment_options,
        default=payment_options
    )


# ==========================================
# 6. FILTER DATA
# ==========================================

if len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.warning("Start date cannot be later than end date.")
    st.stop()


filtered = df[
    (df["TransactionDate"].dt.date >= start_date) &
    (df["TransactionDate"].dt.date <= end_date) &
    (df["PaymentMethod"].isin(selected_payments))
].copy()


if filtered.empty:
    st.warning(
        "No transactions found for the selected filters. "
        "Please adjust your selections."
    )
    st.stop()


# ==========================================
# 7. TRANSACTION OVERVIEW
# ==========================================

st.header("Transaction Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{filtered['TransactionID'].nunique():,}"
)

col2.metric(
    "Total Transaction Amount",
    f"{filtered['Amount'].sum():,.2f}"
)

col3.metric(
    "Average Transaction Amount",
    f"{filtered['Amount'].mean():,.2f}"
)

col4.metric(
    "Unique Customers",
    f"{filtered['UserID'].nunique():,}"
)

st.caption(
    "Amounts are shown in the dataset's units. "
    "No currency is assumed. Zero-amount transactions are included."
)

st.divider()


# ==========================================
# 8. MONTHLY TRANSACTION TRENDS
# ==========================================

st.header("Monthly Transaction Trends")

monthly = (
    filtered.assign(
        Month=filtered["TransactionDate"].dt.to_period("M")
    )
    .groupby("Month")
    .agg(
        TransactionCount=("TransactionID", "nunique"),
        TotalAmount=("Amount", "sum")
    )
    .reset_index()
)

monthly["Month"] = monthly["Month"].astype(str)

col1, col2 = st.columns(2)

with col1:

    fig1 = px.line(
        monthly,
        x="Month",
        y="TransactionCount",
        markers=True,
        title="Monthly Transaction Volume",
        color_discrete_sequence=["#3B82F6"]
    )

    fig1.update_layout(
        xaxis_title="Month",
        yaxis_title="Number of Transactions",
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig1, width="stretch")


with col2:

    fig2 = px.bar(
        monthly,
        x="Month",
        y="TotalAmount",
        text_auto=".2f",
        title="Monthly Transaction Amount",
        color_discrete_sequence=["#16A085"]
    )

    fig2.update_traces(
        textposition="outside"
    )

    fig2.update_layout(
        xaxis_title="Month",
        yaxis_title="Total Transaction Amount",
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig2, width="stretch")


st.divider()


# ==========================================
# 9. PAYMENT METHOD ANALYSIS
# ==========================================

st.header("Payment Method Analysis")

payment_data = (
    filtered.groupby(
        "PaymentMethod",
        as_index=False
    )
    .agg(
        TransactionCount=("TransactionID", "nunique"),
        TotalAmount=("Amount", "sum")
    )
    .sort_values(
        "TransactionCount",
        ascending=False
    )
)

col1, col2 = st.columns(2)

with col1:

    fig3 = px.pie(
        payment_data,
        names="PaymentMethod",
        values="TransactionCount",
        title="Transaction Distribution by Payment Method",
        hole=0.4
    )

    fig3.update_traces(
        textposition="inside",
        textinfo="label+percent"
    )

    fig3.update_layout(
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig3, width="stretch")


with col2:

    fig4 = px.bar(
        payment_data,
        x="TotalAmount",
        y="PaymentMethod",
        orientation="h",
        text_auto=".2f",
        title="Transaction Amount by Payment Method",
        color_discrete_sequence=["#8E63CE"]
    )

    fig4.update_traces(
        textposition="outside"
    )

    fig4.update_layout(
        xaxis_title="Total Transaction Amount",
        yaxis_title="",
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig4, width="stretch")


st.divider()


# ==========================================
# 10. INSTRUCTOR-WISE TRANSACTION ANALYSIS
# ==========================================

st.header("Instructor Transaction Analysis")

instructor_data = (
    filtered.groupby(
        ["TeacherID", "TeacherName"],
        as_index=False
    )
    .agg(
        TransactionCount=("TransactionID", "nunique"),
        TotalAmount=("Amount", "sum")
    )
)

col1, col2 = st.columns(2)

with col1:

    st.subheader("Top 10 by Transaction Count")

    top_by_count = (
        instructor_data.sort_values(
            "TransactionCount",
            ascending=False
        )
        .head(10)
        .sort_values("TransactionCount", ascending=True)
    )

    fig5 = px.bar(
        top_by_count,
        x="TransactionCount",
        y="TeacherName",
        orientation="h",
        text_auto=True,
        title="Top Instructors by Transaction Count",
        color_discrete_sequence=["#E67E22"]
    )

    fig5.update_traces(
        textposition="outside"
    )

    fig5.update_layout(
        xaxis_title="Number of Transactions",
        yaxis_title="",
        showlegend=False,
        height=450
    )

    st.plotly_chart(fig5, width="stretch")


with col2:

    st.subheader("Top 10 by Transaction Amount")

    top_by_amount = (
        instructor_data.sort_values(
            "TotalAmount",
            ascending=False
        )
        .head(10)
        .sort_values("TotalAmount", ascending=True)
    )

    fig6 = px.bar(
        top_by_amount,
        x="TotalAmount",
        y="TeacherName",
        orientation="h",
        text_auto=".2f",
        title="Top Instructors by Transaction Amount",
        color_discrete_sequence=["#16A085"]
    )

    fig6.update_traces(
        textposition="outside"
    )

    fig6.update_layout(
        xaxis_title="Total Transaction Amount",
        yaxis_title="",
        showlegend=False,
        height=450
    )

    st.plotly_chart(fig6, width="stretch")


st.caption(
    "Transaction count is an activity proxy, "
    "not verified unique course enrollments."
)

st.divider()


# ==========================================
# 11. FREE VS PAID TRANSACTIONS
# ==========================================

st.header("Free vs Paid Transactions")

filtered["TransactionType"] = filtered["Amount"].apply(
    lambda amount: "Free" if amount == 0 else "Paid"
)

free_paid = (
    filtered.groupby(
        "TransactionType",
        as_index=False
    )
    .agg(
        TransactionCount=("TransactionID", "nunique"),
        TotalAmount=("Amount", "sum")
    )
)

col1, col2 = st.columns(2)

with col1:

    fig7 = px.pie(
        free_paid,
        names="TransactionType",
        values="TransactionCount",
        title="Free vs Paid Transaction Distribution",
        hole=0.4
    )

    fig7.update_traces(
        textposition="inside",
        textinfo="label+percent"
    )

    fig7.update_layout(
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig7, width="stretch")


with col2:

    fig8 = px.bar(
        free_paid,
        x="TransactionType",
        y="TransactionCount",
        text_auto=True,
        title="Free and Paid Transaction Counts",
        color_discrete_sequence=["#3B82F6"]
    )

    fig8.update_traces(
        textposition="outside"
    )

    fig8.update_layout(
        xaxis_title="Transaction Type",
        yaxis_title="Number of Transactions",
        showlegend=False,
        height=400
    )

    st.plotly_chart(fig8, width="stretch")


st.caption(
    "Free transactions are identified using an amount of zero. "
    "They are retained in the analysis."
)

st.divider()


# ==========================================
# 12. TRANSACTION RECORDS
# ==========================================

st.header("Transaction Records")

search_term = st.text_input(
    "Search transaction records",
    placeholder="Enter transaction ID, instructor or course name..."
)

display_data = filtered.copy()

if search_term.strip():

    search_mask = (
        display_data["TransactionID"]
        .astype(str)
        .str.contains(search_term, case=False, na=False)
        |
        display_data["TeacherName"]
        .str.contains(search_term, case=False, na=False)
        |
        display_data["CourseName"]
        .str.contains(search_term, case=False, na=False)
    )

    display_data = display_data[search_mask]


display_data = display_data.sort_values(
    "TransactionDate",
    ascending=False
)

# Pagination
rows_per_page = 25

total_pages = max(
    1,
    (len(display_data) + rows_per_page - 1) // rows_per_page
)

page_number = st.selectbox(
    "Select page",
    options=list(range(1, total_pages + 1)),
    format_func=lambda page: f"Page {page} of {total_pages}"
)

start_index = (page_number - 1) * rows_per_page
end_index = start_index + rows_per_page

table_data = display_data.iloc[
    start_index:end_index
][
    [
        "TransactionID",
        "TransactionDate",
        "TeacherName",
        "CourseName",
        "Amount",
        "PaymentMethod"
    ]
].copy()

table_data["TransactionDate"] = (
    table_data["TransactionDate"].dt.strftime("%Y-%m-%d")
)

table_data = table_data.rename(
    columns={
        "TransactionID": "Transaction ID",
        "TransactionDate": "Transaction Date",
        "TeacherName": "Instructor",
        "CourseName": "Course",
        "Amount": "Amount",
        "PaymentMethod": "Payment Method"
    }
)

st.dataframe(
    table_data,
    width="stretch",
    hide_index=True
)

st.caption(
    f"Showing {len(display_data)} matching records. "
    f"Displaying {len(table_data)} records on this page."
)


# ==========================================
# 13. DOWNLOAD REPORT
# ==========================================

csv = filtered.drop(
    columns=["TransactionType"],
    errors="ignore"
).to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Transaction Report",
    data=csv,
    file_name="EduPro_Transaction_Analysis.csv",
    mime="text/csv"
)


# ==========================================
# 14. FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics | Transaction Analysis | "
    "Transaction count is an activity proxy, not verified enrollments."
)
