
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Experience Analysis | EduPro",
    page_icon="📈",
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
# 3. PREPARE TEACHER-LEVEL DATA
# ==========================================

teachers = df.drop_duplicates("TeacherID").copy()

# Calculate course rating using distinct
# instructor-course combinations.

teacher_course_data = (
    df.drop_duplicates(["TeacherID", "CourseID"])
    .groupby("TeacherID", as_index=False)
    .agg(
        AverageCourseRating=("CourseRating", "mean"),
        CoursesAssigned=("CourseID", "nunique")
    )
)

analysis = teachers.merge(
    teacher_course_data,
    on="TeacherID",
    how="left"
)

if analysis.empty:
    st.warning("No instructor data is available.")
    st.stop()


# ==========================================
# 4. PAGE TITLE
# ==========================================

st.title("Experience & Performance Analysis")

st.markdown(
    "Investigate the relationship between teaching experience, "
    "instructor ratings and mapped course quality."
)

st.divider()


# ==========================================
# 5. CORRELATION CALCULATIONS
# ==========================================

experience_teacher_corr = analysis[
    ["YearsOfExperience", "TeacherRating"]
].corr().iloc[0, 1]

experience_course_corr = analysis[
    ["YearsOfExperience", "AverageCourseRating"]
].corr().iloc[0, 1]

avg_experience = analysis["YearsOfExperience"].mean()


# ==========================================
# 6. KEY METRICS
# ==========================================

st.header("Relationship Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Experience vs Instructor Rating",
    f"{experience_teacher_corr:.3f}"
)

col2.metric(
    "Experience vs Course Rating",
    f"{experience_course_corr:.3f}"
)

col3.metric(
    "Average Teaching Experience",
    f"{avg_experience:.1f} years"
)

st.caption(
    "Correlation ranges from -1 to +1. "
    "Positive values indicate a positive linear association, "
    "while negative values indicate a negative linear association. "
    "Correlation does not establish causation."
)

st.divider()


# ==========================================
# 7. EXPERIENCE VS INSTRUCTOR RATING
# ==========================================

st.header("Experience vs Instructor Rating")

fig1 = px.scatter(
    analysis,
    x="YearsOfExperience",
    y="TeacherRating",
    hover_name="TeacherName",
    hover_data={
        "Expertise": True,
        "YearsOfExperience": True,
        "TeacherRating": ":.2f"
    },
    title="Teaching Experience vs Instructor Rating",
    color_discrete_sequence=["#16A085"]
)

fig1.update_traces(
    marker=dict(
        size=11,
        opacity=0.75
    )
)

fig1.update_layout(
    xaxis_title="Years of Teaching Experience",
    yaxis_title="Instructor Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig1, width="stretch")

st.info(
    f"The correlation is {experience_teacher_corr:.3f}, "
    "indicating a positive association between teaching experience "
    "and instructor ratings in this dataset."
)


# ==========================================
# 8. EXPERIENCE VS COURSE QUALITY
# ==========================================

st.header("Experience vs Course Quality")

fig2 = px.scatter(
    analysis,
    x="YearsOfExperience",
    y="AverageCourseRating",
    hover_name="TeacherName",
    hover_data={
        "Expertise": True,
        "YearsOfExperience": True,
        "AverageCourseRating": ":.2f",
        "CoursesAssigned": True
    },
    title="Teaching Experience vs Average Mapped Course Rating",
    color_discrete_sequence=["#8E63CE"]
)

fig2.update_traces(
    marker=dict(
        size=11,
        opacity=0.75
    )
)

fig2.update_layout(
    xaxis_title="Years of Teaching Experience",
    yaxis_title="Average Mapped Course Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig2, width="stretch")

st.info(
    f"The correlation is {experience_course_corr:.3f}, "
    "indicating a weak negative association between teaching "
    "experience and average mapped course ratings."
)

st.caption(
    "Course ratings are averaged across distinct instructor-course "
    "combinations. They are not independent instructor evaluations."
)

st.divider()


# ==========================================
# 9. EXPERIENCE GROUP ANALYSIS
# ==========================================

st.header("Performance by Experience Group")

bins = [0, 5, 10, 15, 20, 25]

labels = [
    "1–5 Years",
    "6–10 Years",
    "11–15 Years",
    "16–20 Years",
    "21–24 Years"
]

analysis["ExperienceGroup"] = pd.cut(
    analysis["YearsOfExperience"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

group_data = (
    analysis.groupby(
        "ExperienceGroup",
        observed=True
    )
    .agg(
        InstructorCount=("TeacherID", "nunique"),
        AverageTeacherRating=("TeacherRating", "mean"),
        AverageCourseRating=("AverageCourseRating", "mean")
    )
    .reset_index()
)


# Instructor rating by experience group
fig3 = px.bar(
    group_data,
    x="ExperienceGroup",
    y="AverageTeacherRating",
    text_auto=".2f",
    hover_data=["InstructorCount"],
    title="Average Instructor Rating by Experience Group",
    color_discrete_sequence=["#3B82F6"]
)

fig3.update_traces(
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Experience Group",
    yaxis_title="Average Instructor Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=400
)

st.plotly_chart(fig3, width="stretch")


# Course rating by experience group
fig4 = px.bar(
    group_data,
    x="ExperienceGroup",
    y="AverageCourseRating",
    text_auto=".2f",
    hover_data=["InstructorCount"],
    title="Average Mapped Course Rating by Experience Group",
    color_discrete_sequence=["#E67E22"]
)

fig4.update_traces(
    textposition="outside"
)

fig4.update_layout(
    xaxis_title="Experience Group",
    yaxis_title="Average Course Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=400
)

st.plotly_chart(fig4, width="stretch")

st.caption(
    "Hover over the bars to see the number of instructors "
    "in each experience group."
)


# ==========================================
# 10. EXPERIENCE GROUP STATISTICS
# ==========================================

st.header("Experience Group Statistics")

group_display = group_data.rename(
    columns={
        "ExperienceGroup": "Experience Group",
        "InstructorCount": "Instructor Count",
        "AverageTeacherRating": "Average Instructor Rating",
        "AverageCourseRating": "Average Course Rating"
    }
)

st.dataframe(
    group_display.round(2),
    width="stretch",
    hide_index=True
)


# ==========================================
# 11. DETAILED INSTRUCTOR ANALYSIS
# ==========================================

st.header("Detailed Instructor Analysis")

search_term = st.text_input(
    "Search instructor",
    placeholder="Enter instructor name or expertise area..."
)

display_analysis = analysis.copy()

if search_term.strip():

    search_mask = (
        display_analysis["TeacherName"]
        .str.contains(search_term, case=False, na=False)
        |
        display_analysis["Expertise"]
        .str.contains(search_term, case=False, na=False)
    )

    display_analysis = display_analysis[search_mask]


display_analysis = (
    display_analysis[
        [
            "TeacherName",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating",
            "AverageCourseRating",
            "CoursesAssigned"
        ]
    ]
    .sort_values(
        "YearsOfExperience",
        ascending=False
    )
    .rename(
        columns={
            "TeacherName": "Instructor Name",
            "Expertise": "Expertise Area",
            "YearsOfExperience": "Experience (Years)",
            "TeacherRating": "Instructor Rating",
            "AverageCourseRating": "Average Course Rating",
            "CoursesAssigned": "Courses Assigned"
        }
    )
)

st.dataframe(
    display_analysis.round(2),
    width="stretch",
    hide_index=True
)

st.caption(
    f"Showing {len(display_analysis)} of {len(analysis)} instructors."
)


# ==========================================
# 12. DOWNLOAD REPORT
# ==========================================

csv = analysis.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Experience Analysis CSV",
    data=csv,
    file_name="EduPro_Experience_Analysis.csv",
    mime="text/csv"
)


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics | Experience and Performance Analysis | "
    "Correlation indicates association, not causation."
)
