
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Course Analytics | EduPro",
    page_icon="📚",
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


# Keep one record per unique course
courses = df.drop_duplicates("CourseID").copy()

if courses.empty:
    st.warning("No course data is available.")
    st.stop()


# ==========================================
# 3. PAGE TITLE
# ==========================================

st.title("Course Analytics")

st.markdown(
    "Explore course quality, category performance, "
    "course levels and pricing patterns."
)

st.divider()


# ==========================================
# 4. FILTERS
# ==========================================

st.sidebar.subheader("Course Controls")

categories = sorted(
    courses["CourseCategory"].dropna().unique().tolist()
)

levels = sorted(
    courses["CourseLevel"].dropna().unique().tolist()
)

with st.sidebar.expander("Course Filter Options", expanded=False):

    selected_categories = st.multiselect(
        "Course Category",
        options=categories,
        default=categories
    )

    selected_levels = st.multiselect(
        "Course Level",
        options=levels,
        default=levels
    )


filtered = courses[
    courses["CourseCategory"].isin(selected_categories) &
    courses["CourseLevel"].isin(selected_levels)
].copy()


if filtered.empty:
    st.warning(
        "No courses found for the selected filters. "
        "Please adjust your selections."
    )
    st.stop()


# ==========================================
# 5. COURSE OVERVIEW
# ==========================================

st.header("Course Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Courses",
    filtered["CourseID"].nunique()
)

col2.metric(
    "Average Course Rating",
    f"{filtered['CourseRating'].mean():.2f} / 5"
)

col3.metric(
    "Average Course Price",
    f"{filtered['CoursePrice'].mean():.2f}"
)

col4.metric(
    "Average Duration",
    f"{filtered['CourseDuration'].mean():.1f}"
)

st.caption(
    "Average course price includes zero-priced courses. "
    "No currency unit is specified in the source dataset."
)

st.divider()


# ==========================================
# 6. CATEGORY PERFORMANCE
# ==========================================

st.header("Course Quality by Category")

category_data = (
    filtered.groupby(
        "CourseCategory",
        as_index=False
    )
    .agg(
        AverageRating=("CourseRating", "mean"),
        CourseCount=("CourseID", "nunique")
    )
    .sort_values(
        "AverageRating",
        ascending=True
    )
)

fig1 = px.bar(
    category_data,
    x="AverageRating",
    y="CourseCategory",
    orientation="h",
    text_auto=".2f",
    hover_data=["CourseCount"],
    title="Average Course Rating by Category"
)

fig1.update_traces(
    marker_color="#16A085",
    textposition="outside"
)

fig1.update_layout(
    xaxis_title="Average Course Rating",
    yaxis_title="",
    xaxis_range=[0, 5.5],
    showlegend=False,
    height=550
)

st.plotly_chart(fig1, width="stretch")


# ==========================================
# 7. COURSE LEVEL ANALYSIS
# ==========================================

st.header("Course Level Analysis")

level_data = (
    filtered.groupby(
        "CourseLevel",
        as_index=False
    )
    .agg(
        AverageRating=("CourseRating", "mean"),
        CourseCount=("CourseID", "nunique")
    )
)

col1, col2 = st.columns(2)

with col1:

    fig2 = px.bar(
        level_data,
        x="CourseLevel",
        y="AverageRating",
        text_auto=".2f",
        hover_data=["CourseCount"],
        title="Average Rating by Course Level"
    )

    fig2.update_traces(
        marker_color="#3B82F6",
        textposition="outside"
    )

    fig2.update_layout(
        xaxis_title="Course Level",
        yaxis_title="Average Course Rating",
        yaxis_range=[0, 5.5],
        showlegend=False,
        height=450
    )

    st.plotly_chart(fig2, width="stretch")


with col2:

    fig3 = px.pie(
        level_data,
        names="CourseLevel",
        values="CourseCount",
        title="Distribution of Courses by Level",
        hole=0.4
    )

    fig3.update_traces(
        textposition="inside",
        textinfo="label+percent"
    )

    fig3.update_layout(
        showlegend=False,
        height=450
    )

    st.plotly_chart(fig3, width="stretch")


# ==========================================
# 8. CATEGORY VS LEVEL HEATMAP
# ==========================================

st.header("Category vs Course Level")

heatmap_data = filtered.pivot_table(
    index="CourseCategory",
    columns="CourseLevel",
    values="CourseRating",
    aggfunc="mean"
)

fig4 = px.imshow(
    heatmap_data,
    text_auto=".2f",
    color_continuous_scale="RdYlGn",
    aspect="auto",
    zmin=0,
    zmax=5,
    labels={
        "x": "Course Level",
        "y": "Course Category",
        "color": "Average Rating"
    },
    title="Average Course Rating by Category and Level"
)

fig4.update_layout(
    height=550
)

st.plotly_chart(fig4, width="stretch")

st.caption(
    "Blank heatmap cells indicate that no course was available "
    "for that category and level combination."
)


# ==========================================
# 9. TOP AND LOW RATED COURSES
# ==========================================

st.header("Course Performance Ranking")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Top 10 Courses")

    top_courses = (
        filtered.sort_values(
            ["CourseRating", "CourseName"],
            ascending=[False, True]
        )
        .head(10)
    )

    top_display = top_courses[
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseRating"
        ]
    ].rename(
        columns={
            "CourseID": "Course ID",
            "CourseName": "Course Name",
            "CourseCategory": "Category",
            "CourseLevel": "Level",
            "CourseRating": "Rating"
        }
    )

    st.dataframe(
        top_display,
        width="stretch",
        hide_index=True
    )


with col2:

    st.subheader("Bottom 10 Courses")

    bottom_courses = (
        filtered.sort_values(
            ["CourseRating", "CourseName"],
            ascending=[True, True]
        )
        .head(10)
    )

    bottom_display = bottom_courses[
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseRating"
        ]
    ].rename(
        columns={
            "CourseID": "Course ID",
            "CourseName": "Course Name",
            "CourseCategory": "Category",
            "CourseLevel": "Level",
            "CourseRating": "Rating"
        }
    )

    st.dataframe(
        bottom_display,
        width="stretch",
        hide_index=True
    )


# ==========================================
# 10. COURSE PRICE ANALYSIS
# ==========================================

st.header("Course Pricing Analysis")

fig5 = px.scatter(
    filtered,
    x="CoursePrice",
    y="CourseRating",
    hover_name="CourseName",
    hover_data={
        "CourseCategory": True,
        "CourseLevel": True,
        "CourseDuration": True,
        "CoursePrice": ":.2f",
        "CourseRating": ":.2f"
    },
    title="Course Price vs Course Rating",
    color_discrete_sequence=["#E67E22"]
)

fig5.update_traces(
    marker=dict(
        size=11,
        opacity=0.75
    )
)

fig5.update_layout(
    xaxis_title="Course Price",
    yaxis_title="Course Rating",
    yaxis_range=[0, 5.5],
    showlegend=False,
    height=450
)

st.plotly_chart(fig5, width="stretch")


# ==========================================
# 11. COMPLETE COURSE TABLE
# ==========================================

st.header("Course Details")

search_term = st.text_input(
    "Search courses",
    placeholder="Enter course name, category or course ID..."
)

display_courses = filtered.copy()

if search_term.strip():

    search_mask = (
        display_courses["CourseName"]
        .str.contains(search_term, case=False, na=False)
        |
        display_courses["CourseCategory"]
        .str.contains(search_term, case=False, na=False)
        |
        display_courses["CourseID"]
        .str.contains(search_term, case=False, na=False)
    )

    display_courses = display_courses[search_mask]


display_courses = (
    display_courses[
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CoursePrice",
            "CourseDuration",
            "CourseRating"
        ]
    ]
    .sort_values(
        "CourseRating",
        ascending=False
    )
    .rename(
        columns={
            "CourseID": "Course ID",
            "CourseName": "Course Name",
            "CourseCategory": "Category",
            "CourseLevel": "Level",
            "CoursePrice": "Price",
            "CourseDuration": "Duration",
            "CourseRating": "Rating"
        }
    )
)

st.dataframe(
    display_courses,
    width="stretch",
    hide_index=True
)

st.caption(
    f"Showing {len(display_courses)} of {len(filtered)} courses."
)


# ==========================================
# 12. DOWNLOAD REPORT
# ==========================================

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Course Analysis CSV",
    data=csv,
    file_name="EduPro_Course_Analysis.csv",
    mime="text/csv"
)


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics | Course Quality Evaluation"
)
