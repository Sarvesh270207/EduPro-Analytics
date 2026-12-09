
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EduPro | Dashboard Overview",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# 2. LOAD DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dashboard_data"


@st.cache_data
def load_data():

    dashboard = pd.read_csv(
        DATA_DIR / "integrated_dashboard_data.csv"
    )

    instructors = pd.read_csv(
        DATA_DIR / "instructor_summary.csv"
    )

    return dashboard, instructors


try:
    df, instructors = load_data()

except FileNotFoundError:
    st.error(
        "Dashboard data files not found. "
        "Please check your dashboard_data folder."
    )
    st.stop()


# ==========================================
# 3. DASHBOARD TITLE
# ==========================================

st.title("EduPro Instructor & Course Analytics")

st.markdown(
    "An analytical dashboard to evaluate instructor "
    "performance, course quality and transaction trends."
)

st.divider()


# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Dashboard Controls")
st.sidebar.caption("Use the filters below to explore the data.")

expertise_options = sorted(
    df["Expertise"].dropna().unique().tolist()
)

category_options = sorted(
    df["CourseCategory"].dropna().unique().tolist()
)

level_options = sorted(
    df["CourseLevel"].dropna().unique().tolist()
)

# Keep filters inside a collapsible section
with st.sidebar.expander("Filter Options", expanded=False):

    selected_expertise = st.multiselect(
        "Instructor Expertise",
        options=expertise_options,
        default=expertise_options,
        help="Select one or more instructor expertise areas."
    )

    selected_category = st.multiselect(
        "Course Category",
        options=category_options,
        default=category_options,
        help="Select one or more course categories."
    )

    selected_level = st.multiselect(
        "Course Level",
        options=level_options,
        default=level_options,
        help="Select one or more course levels."
    )

    rating_range = st.slider(
        "Teacher Rating Range",
        min_value=1.0,
        max_value=5.0,
        value=(1.0, 5.0),
        step=0.1
    )


# ==========================================
# 5. FILTER DATA
# ==========================================

filtered_df = df[
    (df["Expertise"].isin(selected_expertise)) &
    (df["CourseCategory"].isin(selected_category)) &
    (df["CourseLevel"].isin(selected_level)) &
    (df["TeacherRating"].between(
        rating_range[0],
        rating_range[1]
    ))
].copy()


if filtered_df.empty:
    st.warning(
        "No data available for the selected filters. "
        "Please adjust your filter selections."
    )
    st.stop()


# Unique instructor and course datasets
filtered_teachers = (
    filtered_df.drop_duplicates("TeacherID")
)

filtered_courses = (
    filtered_df.drop_duplicates("CourseID")
)


# ==========================================
# 6. PLATFORM OVERVIEW
# ==========================================

st.header("Platform Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Instructors",
    filtered_teachers["TeacherID"].nunique()
)

col2.metric(
    "Total Courses",
    filtered_courses["CourseID"].nunique()
)

col3.metric(
    "Average Instructor Rating",
    f"{filtered_teachers['TeacherRating'].mean():.2f}"
)

col4.metric(
    "Average Course Rating",
    f"{filtered_courses['CourseRating'].mean():.2f}"
)

st.caption(
    "KPIs reflect the data available after applying the selected filters."
)

st.divider()


# ==========================================
# 7. INSTRUCTOR PERFORMANCE
# ==========================================

st.header("Instructor Performance")

instructor_performance = (
    filtered_teachers[
        ["TeacherID", "TeacherName", "TeacherRating"]
    ]
    .sort_values(
        "TeacherRating",
        ascending=False
    )
    .head(10)
)

fig1 = px.bar(
    instructor_performance.sort_values(
        "TeacherRating",
        ascending=True
    ),
    x="TeacherRating",
    y="TeacherName",
    orientation="h",
    title="Top 10 Instructors by Rating",
    text_auto=".2f"
)

fig1.update_traces(
    marker_color="#3B82F6",
    textposition="outside"
)

fig1.update_layout(
    xaxis_title="Instructor Rating",
    yaxis_title="",
    xaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig1, width="stretch")


# ==========================================
# 8. EXPERIENCE VS TEACHER RATING
# ==========================================

st.header("Experience vs Instructor Rating")

experience_data = (
    filtered_teachers[
        [
            "TeacherID",
            "TeacherName",
            "YearsOfExperience",
            "TeacherRating"
        ]
    ]
    .drop_duplicates("TeacherID")
)

fig2 = px.scatter(
    experience_data,
    x="YearsOfExperience",
    y="TeacherRating",
    hover_name="TeacherName",
    title="Years of Experience vs Instructor Rating",
    color_discrete_sequence=["#3B82F6"],
    hover_data={
        "YearsOfExperience": True,
        "TeacherRating": ":.2f"
    }
)

fig2.update_traces(
    marker=dict(
        size=10,
        opacity=0.75
    )
)

fig2.update_layout(
    xaxis_title="Years of Experience",
    yaxis_title="Instructor Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig2, width="stretch")


# ==========================================
# 9. COURSE QUALITY ANALYSIS
# ==========================================

st.header("Course Quality Analysis")

category_rating = (
    filtered_courses.groupby(
        "CourseCategory",
        as_index=False
    )
    .agg(
        AverageCourseRating=("CourseRating", "mean")
    )
    .sort_values(
        "AverageCourseRating",
        ascending=False
    )
)

fig3 = px.bar(
    category_rating,
    x="CourseCategory",
    y="AverageCourseRating",
    title="Average Course Rating by Category",
    text_auto=".2f"
)

fig3.update_traces(
    marker_color="#16A085",
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Course Category",
    yaxis_title="Average Course Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig3, width="stretch")


# ==========================================
# 10. EXPERTISE ANALYSIS
# ==========================================

st.header("Instructor Expertise Analysis")

expertise_rating = (
    filtered_teachers.groupby(
        "Expertise",
        as_index=False
    )
    .agg(
        AverageTeacherRating=("TeacherRating", "mean")
    )
    .sort_values(
        "AverageTeacherRating",
        ascending=False
    )
)

fig4 = px.bar(
    expertise_rating,
    x="Expertise",
    y="AverageTeacherRating",
    title="Average Instructor Rating by Expertise",
    text_auto=".2f"
)

fig4.update_traces(
    marker_color="#8E63CE",
    textposition="outside"
)

fig4.update_layout(
    xaxis_title="Expertise Area",
    yaxis_title="Average Instructor Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig4, width="stretch")


# ==========================================
# 11. TRANSACTION ANALYSIS
# ==========================================

st.header("Transaction Analysis")

transaction_data = (
    filtered_df.groupby(
        ["TeacherID", "TeacherName"],
        as_index=False
    )
    .agg(
        TransactionCount=(
            "TransactionID",
            "nunique"
        )
    )
    .sort_values(
        "TransactionCount",
        ascending=False
    )
    .head(10)
)

fig5 = px.bar(
    transaction_data.sort_values(
        "TransactionCount",
        ascending=True
    ),
    x="TransactionCount",
    y="TeacherName",
    orientation="h",
    title="Top 10 Instructors by Transaction Count",
    text_auto=True
)

fig5.update_traces(
    marker_color="#E67E22",
    textposition="outside"
)

fig5.update_layout(
    xaxis_title="Number of Transactions",
    yaxis_title="",
    showlegend=False,
    height=450
)

st.plotly_chart(fig5, width="stretch")


# ==========================================
# 12. DATA TABLE
# ==========================================

st.header("Instructor Performance Details")

display_table = instructor_performance.rename(
    columns={
        "TeacherID": "Instructor ID",
        "TeacherName": "Instructor Name",
        "TeacherRating": "Instructor Rating"
    }
)

st.dataframe(
    display_table,
    width="stretch",
    hide_index=True
)


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics Dashboard | "
    "Transaction count is used as an enrollment proxy, "
    "not verified unique enrollments."
)
