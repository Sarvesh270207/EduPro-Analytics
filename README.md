# EduPro Analytics
### Instructor Performance and Course Quality Evaluation

A data analytics project developed as part of the **Unified Mentor Data Analyst Internship**.

## Project Overview

EduPro Analytics focuses on evaluating instructor performance, course quality, teaching experience and transaction activity on an online learning platform.

The project uses Python for data analysis and Streamlit for an interactive dashboard.

## Objectives

- Analyse instructor ratings and performance.
- Study the relationship between experience and ratings.
- Evaluate course quality across categories.
- Compare instructor performance by expertise.
- Analyse transaction activity.
- Generate actionable recommendations.

## Tech Stack

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Plotly
- Streamlit
- Excel

## Dataset

| Dataset | Records |
|---|---:|
| Users | 3,000 |
| Teachers | 60 |
| Courses | 60 |
| Transactions | 10,000 |

## Key Findings

- Experience and instructor ratings have a positive correlation of approximately **+0.598**.
- Experience and average mapped course ratings have a weak negative correlation of approximately **-0.138**.
- Marketing has the highest average instructor rating (**4.29/5**).
- Marketing has the highest average course rating (**3.72/5**).
- Two instructors account for approximately **60.86% of recorded transactions**.

*These findings are descriptive and do not establish causation.*

## Dashboard Pages

1. Dashboard Overview
2. Instructor Analytics
3. Course Analytics
4. Experience Analysis
5. Transaction Analytics
6. Insights & Recommendations

## Run Locally

```bash
git clone https://github.com/Sarvesh270207/EduPro-Analytics.git
cd EduPro-Analytics
pip install -r requirements.txt
streamlit run Dashboard_Overview.py
```

## Author

**Sarvesh Sanjay Pal**  
FY BCA (Artificial Intelligence), Pillai University  
Data Analyst Intern at Unified Mentor
