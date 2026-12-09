
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Insights | EduPro",
    page_icon="💡",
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
    st.error("Dashboard data file not found.")
    st.stop()

# ==========================================
# 3. PREPARE ANALYTICAL DATA
# ==========================================

teachers = df.drop_duplicates("TeacherID").copy()
courses = df.drop_duplicates("CourseID").copy()

teacher_courses = (
    df.drop_duplicates(["TeacherID", "CourseID"])
    .groupby("TeacherID", as_index=False)
    .agg(
        AverageCourseRating=("CourseRating", "mean"),
        CoursesAssigned=("CourseID", "nunique")
    )
)

teacher_analysis = teachers.merge(
    teacher_courses,
    on="TeacherID",
    how="left"
)

teacher_transactions = (
    df.groupby("TeacherID", as_index=False)
    .agg(
        TransactionCount=("TransactionID", "nunique")
    )
)

# ==========================================
# 4. PAGE TITLE
# ==========================================

st.title("Insights & Recommendations")

st.markdown(
    "Key findings from instructor performance, course quality "
    "and transaction activity across the EduPro platform."
)

st.divider()

# ==========================================
# 5. KEY PERFORMANCE INDICATORS
# ==========================================

st.header("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Instructors",
    f"{teachers['TeacherID'].nunique():,}"
)

col2.metric(
    "Total Courses",
    f"{courses['CourseID'].nunique():,}"
)

col3.metric(
    "Average Teacher Rating",
    f"{teachers['TeacherRating'].mean():.2f}/5"
)

col4.metric(
    "Average Course Rating",
    f"{courses['CourseRating'].mean():.2f}/5"
)

st.divider()

# ==========================================
# 6. EXPERIENCE AND PERFORMANCE
# ==========================================

st.header("Finding 1: Experience and Instructor Performance")

experience_corr = teacher_analysis[
    ["YearsOfExperience", "TeacherRating"]
].corr().iloc[0, 1]

course_corr = teacher_analysis[
    ["YearsOfExperience", "AverageCourseRating"]
].corr().iloc[0, 1]

col1, col2 = st.columns(2)

col1.metric(
    "Experience vs Teacher Rating",
    f"{experience_corr:+.3f}"
)

col2.metric(
    "Experience vs Average Course Rating",
    f"{course_corr:+.3f}"
)

st.markdown(
    f"""
    - Teaching experience has a **positive association** with
      instructor ratings (correlation: **{experience_corr:+.3f}**).
    - Teaching experience has a **weak negative association**
      with average mapped course ratings
      (correlation: **{course_corr:+.3f}**).
    """
)

st.info(
    "Experience is associated with instructor ratings in this dataset, "
    "but it does not establish that experience causes better performance."
)

# ==========================================
# 7. INSTRUCTOR RATING VS COURSE QUALITY
# ==========================================

st.header("Finding 2: Instructor Rating vs Course Quality")

rating_corr = teacher_analysis[
    ["TeacherRating", "AverageCourseRating"]
].corr().iloc[0, 1]

st.metric(
    "Teacher Rating vs Average Course Rating",
    f"{rating_corr:+.3f}"
)

fig1 = px.scatter(
    teacher_analysis,
    x="TeacherRating",
    y="AverageCourseRating",
    hover_name="TeacherName",
    color="Expertise",
    title="Instructor Rating vs Average Mapped Course Rating",
    labels={
        "TeacherRating": "Instructor Rating",
        "AverageCourseRating": "Average Course Rating",
        "Expertise": "Expertise"
    }
)

fig1.update_layout(
    xaxis_range=[0, 5],
    yaxis_range=[0, 5]
)

st.plotly_chart(fig1, width="stretch")

st.write(
    f"""
    The correlation is **{rating_corr:+.3f}**, indicating a weak
    negative association in this dataset.

    Instructor ratings and course ratings should therefore be
    evaluated as separate performance indicators.
    """
)

st.caption(
    "Average course ratings are calculated from distinct instructor-course "
    "combinations. Instructor-course mappings are inferred from transaction records."
)

st.divider()

# ==========================================
# 8. PERFORMANCE BY EXPERTISE
# ==========================================

st.header("Finding 3: Instructor Performance by Expertise")

expertise_data = (
    teachers.groupby("Expertise", as_index=False)
    .agg(
        AverageTeacherRating=("TeacherRating", "mean"),
        InstructorCount=("TeacherID", "nunique")
    )
    .sort_values("AverageTeacherRating", ascending=True)
)

fig2 = px.bar(
    expertise_data,
    x="AverageTeacherRating",
    y="Expertise",
    orientation="h",
    text="AverageTeacherRating",
    hover_data=["InstructorCount"],
    title="Average Instructor Rating by Expertise",
    labels={
        "AverageTeacherRating": "Average Instructor Rating",
        "Expertise": "Expertise"
    }
)

fig2.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

fig2.update_layout(
    xaxis_range=[0, 5],
    showlegend=False
)

st.plotly_chart(fig2, width="stretch")

best_expertise = expertise_data.iloc[-1]
lowest_expertise = expertise_data.iloc[0]

col1, col2 = st.columns(2)

col1.metric(
    "Highest-Rated Expertise",
    best_expertise["Expertise"]
)

col1.caption(
    f"Average instructor rating: "
    f"{best_expertise['AverageTeacherRating']:.2f}/5"
)

col2.metric(
    "Lowest-Rated Expertise",
    lowest_expertise["Expertise"]
)

col2.caption(
    f"Average instructor rating: "
    f"{lowest_expertise['AverageTeacherRating']:.2f}/5"
)

st.caption(
    "Group averages should be interpreted alongside the number of instructors "
    "in each expertise area."
)

st.divider()

# ==========================================
# 9. COURSE QUALITY BY CATEGORY
# ==========================================

st.header("Finding 4: Course Quality by Category")

category_data = (
    courses.groupby("CourseCategory", as_index=False)
    .agg(
        AverageCourseRating=("CourseRating", "mean"),
        CourseCount=("CourseID", "nunique")
    )
    .sort_values("AverageCourseRating", ascending=True)
)

fig3 = px.bar(
    category_data,
    x="AverageCourseRating",
    y="CourseCategory",
    orientation="h",
    text="AverageCourseRating",
    hover_data=["CourseCount"],
    title="Average Course Rating by Category",
    labels={
        "AverageCourseRating": "Average Course Rating",
        "CourseCategory": "Course Category"
    }
)

fig3.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

fig3.update_layout(
    xaxis_range=[0, 5],
    showlegend=False
)

st.plotly_chart(fig3, width="stretch")

best_category = category_data.iloc[-1]
lowest_category = category_data.iloc[0]

col1, col2 = st.columns(2)

col1.metric(
    "Highest-Rated Category",
    best_category["CourseCategory"]
)

col1.caption(
    f"Average course rating: "
    f"{best_category['AverageCourseRating']:.2f}/5"
)

col2.metric(
    "Lowest-Rated Category",
    lowest_category["CourseCategory"]
)

col2.caption(
    f"Average course rating: "
    f"{lowest_category['AverageCourseRating']:.2f}/5"
)

st.divider()

# ==========================================
# 10. TRANSACTION CONCENTRATION
# ==========================================

st.header("Finding 5: Transaction Concentration")

transaction_data = teacher_transactions.merge(
    teachers[["TeacherID", "TeacherName", "TeacherRating"]],
    on="TeacherID",
    how="left"
).sort_values("TransactionCount", ascending=False)

total_transactions = transaction_data["TransactionCount"].sum()

top_two = transaction_data.head(2)

top_two_transactions = top_two["TransactionCount"].sum()

top_two_share = (
    top_two_transactions / total_transactions * 100
    if total_transactions else 0
)

col1, col2 = st.columns(2)

col1.metric(
    "Transactions by Top 2 Instructors",
    f"{top_two_transactions:,}"
)

col2.metric(
    "Share of Total Transactions",
    f"{top_two_share:.2f}%"
)

fig4 = px.bar(
    transaction_data.head(10).sort_values("TransactionCount"),
    x="TransactionCount",
    y="TeacherName",
    orientation="h",
    text="TransactionCount",
    title="Top 10 Instructors by Transaction Count",
    labels={
        "TransactionCount": "Number of Transactions",
        "TeacherName": "Instructor"
    }
)

fig4.update_layout(showlegend=False)

st.plotly_chart(fig4, width="stretch")

st.write("**Top two instructors by transaction count:**")

for _, row in top_two.iterrows():
    st.write(
        f"- {row['TeacherName']}: "
        f"{row['TransactionCount']:,} transactions"
    )

st.warning(
    "A small number of instructors account for a large share of recorded "
    "transactions. Transaction count is an activity proxy, not verified "
    "unique enrollments."
)

st.divider()

# ==========================================
# 11. RECOMMENDATIONS
# ==========================================

st.header("Recommendations")

recommendations = [
    (
        "Strengthen instructor development",
        "Use regular performance reviews and targeted training to support "
        "instructors with lower ratings."
    ),
    (
        "Review lower-rated courses",
        "Investigate course content, structure and learner feedback in "
        "categories with lower average ratings."
    ),
    (
        "Evaluate expertise areas carefully",
        "Compare instructor performance across expertise areas while considering "
        "the number of instructors in each group."
    ),
    (
        "Investigate transaction concentration",
        "Review why two instructors account for a large share of recorded "
        "transactions and assess the platform's dependence on them."
    ),
    (
        "Use multiple performance indicators",
        "Evaluate instructors using instructor ratings, mapped course quality "
        "and transaction activity rather than relying on one metric."
    ),
    (
        "Validate instructor-course assignments",
        "Verify inferred instructor-course relationships against official "
        "assignment records before making operational decisions."
    )
]

for title, description in recommendations:
    with st.expander(title):
        st.write(description)

# ==========================================
# 12. DOWNLOAD ANALYSIS
# ==========================================

report = teacher_analysis.merge(
    teacher_transactions,
    on="TeacherID",
    how="left"
)

st.download_button(
    label="Download Instructor Insights Data",
    data=report.to_csv(index=False).encode("utf-8"),
    file_name="EduPro_Insights_Data.csv",
    mime="text/csv"
)

st.divider()

# ==========================================
# 13. METHODOLOGY AND LIMITATIONS
# ==========================================

with st.expander("Methodology and Limitations"):
    st.markdown(
        """
        - Instructor-level data uses one record per TeacherID.
        - Course-level analysis uses one record per CourseID.
        - Instructor-course mappings are inferred from transaction records.
        - Transaction count is used as an activity proxy, not confirmed
          enrollment data.
        - Correlation indicates association, not causation.
        - Findings are descriptive and depend on the available dataset.
        """
    )

st.caption(
    "EduPro Analytics | Descriptive analysis based on the available dataset."
)
