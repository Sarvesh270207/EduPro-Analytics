
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Instructor Analytics | EduPro",
    page_icon="👨‍🏫",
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
# 3. INSTRUCTOR-LEVEL DATASET
# ==========================================

teachers = df.drop_duplicates("TeacherID").copy()

if teachers.empty:
    st.warning("No instructor data is available.")
    st.stop()


# ==========================================
# 4. PAGE TITLE
# ==========================================

st.title("Instructor Analytics")

st.markdown(
    "Explore instructor ratings, teaching experience, "
    "expertise areas and performance comparisons."
)

st.divider()


# ==========================================
# 5. KEY PERFORMANCE INDICATORS
# ==========================================

st.header("Instructor Performance Overview")

col1, col2, col3, col4 = st.columns(4)

avg_rating = teachers["TeacherRating"].mean()
avg_experience = teachers["YearsOfExperience"].mean()

experience_correlation = teachers[
    ["YearsOfExperience", "TeacherRating"]
].corr().iloc[0, 1]

col1.metric(
    "Total Instructors",
    teachers["TeacherID"].nunique()
)

col2.metric(
    "Average Instructor Rating",
    f"{avg_rating:.2f} / 5"
)

col3.metric(
    "Average Experience",
    f"{avg_experience:.1f} years"
)

col4.metric(
    "Experience-Rating Correlation",
    f"{experience_correlation:.3f}"
)

st.caption(
    "Correlation measures the strength and direction of a linear association. "
    "It does not establish causation."
)

st.divider()


# ==========================================
# 6. INSTRUCTOR PERFORMANCE RANKING
# ==========================================

st.header("Instructor Performance Ranking")

ranking = (
    teachers[
        [
            "TeacherID",
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating"
        ]
    ]
    .sort_values(
        "TeacherRating",
        ascending=False
    )
)

top_10 = ranking.head(10).sort_values(
    "TeacherRating",
    ascending=True
)

fig1 = px.bar(
    top_10,
    x="TeacherRating",
    y="TeacherName",
    orientation="h",
    text_auto=".2f",
    hover_data=[
        "Expertise",
        "YearsOfExperience"
    ],
    title="Top 10 Instructors by Rating"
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
    height=500
)

st.plotly_chart(fig1, width="stretch")


# ==========================================
# 7. EXPERIENCE ANALYSIS
# ==========================================

st.header("Experience vs Instructor Rating")

fig2 = px.scatter(
    teachers,
    x="YearsOfExperience",
    y="TeacherRating",
    hover_name="TeacherName",
    hover_data={
        "Expertise": True,
        "YearsOfExperience": True,
        "TeacherRating": ":.2f"
    },
    title="Teaching Experience and Instructor Ratings",
    color_discrete_sequence=["#16A085"]
)

fig2.update_traces(
    marker=dict(
        size=11,
        opacity=0.75
    )
)

fig2.update_layout(
    xaxis_title="Years of Teaching Experience",
    yaxis_title="Instructor Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig2, width="stretch")

st.info(
    f"The correlation between teaching experience and instructor rating "
    f"is {experience_correlation:.3f}. "
    "This indicates a positive association in this dataset, "
    "but does not prove that experience causes higher ratings."
)


# ==========================================
# 8. EXPERTISE ANALYSIS
# ==========================================

st.header("Performance by Expertise")

expertise = (
    teachers.groupby(
        "Expertise",
        as_index=False
    )
    .agg(
        AverageRating=("TeacherRating", "mean"),
        InstructorCount=("TeacherID", "nunique")
    )
    .sort_values(
        "AverageRating",
        ascending=True
    )
)

fig3 = px.bar(
    expertise,
    x="AverageRating",
    y="Expertise",
    orientation="h",
    text_auto=".2f",
    hover_data=["InstructorCount"],
    title="Average Instructor Rating by Expertise"
)

fig3.update_traces(
    marker_color="#8E63CE",
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Average Instructor Rating",
    yaxis_title="Expertise Area",
    xaxis_range=[0, 5.5],
    showlegend=False,
    height=550
)

st.plotly_chart(fig3, width="stretch")

st.caption(
    "Hover over each bar to see the number of instructors "
    "included in that expertise area's average."
)


# ==========================================
# 9. DETAILED INSTRUCTOR TABLE
# ==========================================

st.header("Instructor Records")

st.markdown(
    "Search and explore the instructor performance records."
)

search_term = st.text_input(
    "Search by instructor name or expertise",
    placeholder="Enter an instructor name or expertise area..."
)

display_ranking = ranking.copy()

if search_term.strip():

    search_mask = (
        display_ranking["TeacherName"]
        .str.contains(search_term, case=False, na=False)
        |
        display_ranking["Expertise"]
        .str.contains(search_term, case=False, na=False)
    )

    display_ranking = display_ranking[search_mask]


display_ranking = display_ranking.rename(
    columns={
        "TeacherID": "Instructor ID",
        "TeacherName": "Instructor Name",
        "Expertise": "Expertise Area",
        "YearsOfExperience": "Experience (Years)",
        "TeacherRating": "Instructor Rating"
    }
)

st.dataframe(
    display_ranking,
    width="stretch",
    hide_index=True
)

st.caption(
    f"Showing {len(display_ranking)} of {len(ranking)} instructors."
)


# ==========================================
# 10. FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics | Instructor Performance Analysis"
)
