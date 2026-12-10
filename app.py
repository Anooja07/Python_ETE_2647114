import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
st.title("Student Performance Analytics and Management System")

# Module 1: numpy and pandas
# Load dataset
df = pd.read_csv("StudentPerformanceFactors.csv")
st.header("1. Dataset Analysis")
st.subheader("First 10 Records")
st.dataframe(df.head(10))
# Display dataset information
st.subheader("Dataset Information")
st.write(df.shape)
st.write(df.dtypes)
st.write("Dataset missing val counts:")
st.write(df.isnull().sum())
# Handle missing values
for col in df.columns:
    if df[col].isnull().any():
        if df[col].dtype == "object":
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])
st.write("Dataset after cleaning missing vals:")
st.write(df.isnull().sum())
# Mean median mode
scores = df["Exam_Score"].to_numpy()
hours = df["Hours_Studied"].to_numpy()
st.subheader("Statistical Calculations")
st.write("Mean:", np.mean(scores))
st.write("Median:", np.median(scores))
st.write("Standard Deviation:", np.std(scores))
st.write("Minimum Study Hours:", np.min(hours))
st.write("Maximum Study Hours:", np.max(hours))
st.write("Students scoring above 80:", np.sum(scores > 80))
# Column creation
df["Study_Efficiency"] = (df["Exam_Score"] / df["Hours_Studied"].replace(0, np.nan)).fillna(0)
df["Performance_Category"] = np.where(df["Exam_Score"] >= 80, "Excellent",np.where(df["Exam_Score"] >= 60, "Good", "Needs Improvement"))
st.subheader("Updated Dataset")
st.dataframe(df.tail(10))

# Module 2: data visualization
st.header("2. Data Exploration and Visualization")
# Filters in sidebar
st.sidebar.header("Filters")
gender_options = ["All"] + sorted(df["Gender"].dropna().unique().tolist())
gender = st.sidebar.radio("Gender", gender_options)
parent = st.sidebar.multiselect(
    "Parental Involvement",
    df["Parental_Involvement"].dropna().unique(),
    default=df["Parental_Involvement"].dropna().unique()
)
resources = st.sidebar.multiselect(
    "Access to Resources",
    df["Access_to_Resources"].dropna().unique(),
    default=df["Access_to_Resources"].dropna().unique()
)
motivation = st.sidebar.select_slider(
    "Motivation Level",
    options=["Low", "Medium", "High"],
    value="High",
)
# Apply filters
filtered_df = df[
    ((df["Gender"] == gender) if gender != "All" else True) &
    (df["Parental_Involvement"].isin(parent)) &
    (df["Access_to_Resources"].isin(resources)) &
    (df["Motivation_Level"] == motivation)
]
# Display overall statistics
st.subheader("Student Statistics")
if not filtered_df.empty:
    col1, col2, col3 = st.columns(3)
    col1.metric("Average Exam Score",
                round(filtered_df["Exam_Score"].mean(), 2))
    col2.metric("Average Attendance",
                round(filtered_df["Attendance"].mean(), 2))
    col3.metric("Average Study Hours",
                round(filtered_df["Hours_Studied"].mean(), 2))
    # Bar chart
    st.subheader("Average Exam Score by Gender")
    fig, ax = plt.subplots()
    filtered_df.groupby("Gender")["Exam_Score"].mean().plot(
        kind="bar", ax=ax
    )
    ax.set_ylabel("Average Exam Score")
    st.pyplot(fig)
    plt.close(fig)
    # Pie chart
    st.subheader("Performance Categories")
    fig, ax = plt.subplots()
    filtered_df["Performance_Category"].value_counts().plot(
        kind="pie", autopct="%1.1f%%", ax=ax
    )
    ax.set_ylabel("")
    st.pyplot(fig)
    plt.close(fig)
    # Histogram
    st.subheader("Exam Score Distribution")
    fig, ax = plt.subplots()
    ax.hist(filtered_df["Exam_Score"], bins=10, edgecolor="black")
    ax.set_xlabel("Exam Score")
    ax.set_ylabel("Number of Students")
    st.pyplot(fig)
    plt.close(fig)
    # Scatter plot
    st.subheader("Study Hours vs Exam Score")
    fig, ax = plt.subplots()
    ax.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"])
    ax.set_xlabel("Hours Studied")
    ax.set_ylabel("Exam Score")
    st.pyplot(fig)
    plt.close(fig)
    # Parental involvement comparison
    st.subheader("Average Score by Parental Involvement")
    summary = filtered_df.groupby(
        "Parental_Involvement"
    )["Exam_Score"].mean().reset_index()
    st.dataframe(summary)
else:
    st.warning("No records found.")
# Download filtered records
st.subheader("Download Student Records")
st.download_button(
    "Download CSV",
    filtered_df.to_csv(index=False),
    "filtered_students.csv",
    "text/csv"
)

# MOodule 3: database oprogramming
st.header("3. Student Database Management")
# Connect to database
conn = sqlite3.connect("student_performance.db")
cursor = conn.cursor()
student_columns = "StudentID, Gender, Hours_Studied, Attendance, Exam_Score"
# Create student table
cursor.execute("""
CREATE TABLE IF NOT EXISTS student (
    StudentID TEXT PRIMARY KEY,
    Gender TEXT,
    Hours_Studied INTEGER,
    Attendance REAL,
    Exam_Score REAL
)
""")
# Insert CSV records if database is empty
cursor.execute("SELECT COUNT(*) FROM student")
if cursor.fetchone()[0] == 0:
    for i, row in df.iterrows():
        cursor.execute("""
        INSERT INTO student
        (StudentID, Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES (?, ?, ?, ?, ?)
        """, (
            "M" + str(i + 101),
            str(row["Gender"]),
            int(row["Hours_Studied"]),
            float(row["Attendance"]),
            float(row["Exam_Score"])
        ))
    conn.commit()
# Database operations menu
choice = st.selectbox(
    "Select Operation",
    ["View Records", "Add Student", "Update Student",
     "Delete Student", "Search Student"]
)
# Read: Display records
if choice == "View Records":
    st.subheader("All Student Records")
    records = pd.read_sql_query(
        "SELECT " + student_columns + " FROM student", conn
    )
    st.dataframe(records)
# Create: Add student
elif choice == "Add Student":
    st.subheader("Add New Student")
    with st.container():
        with st.form("add"):
            gender = st.selectbox("Gender", df["Gender"].unique())
            hours = st.number_input("Hours Studied", 0, 24, 5)
            attendance = st.number_input("Attendance", 0, 100, 80)
            score = st.number_input("Exam Score", 0, 100, 60)
            submit = st.form_submit_button("Add Student")
    if submit:
        cursor.execute(
            "SELECT StudentID FROM student"
        )
        ids = cursor.fetchall()
        numbers = [
            int(x[0][1:]) for x in ids
            if x[0].startswith("M") and x[0][1:].isdigit()
        ]
        new_id = "M" + str(max(numbers, default=100) + 1)
        cursor.execute("""
        INSERT INTO student
        (StudentID, Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES (?, ?, ?, ?, ?)
        """, (new_id, gender, hours, attendance, score))
        conn.commit()
        st.success("Student added. Student ID: " + new_id)
# Update: Modify student
elif choice == "Update Student":
    st.subheader("Update Student Details")
    sid = st.text_input("Enter Student ID")
    if sid:
        cursor.execute(
            "SELECT " + student_columns + " FROM student WHERE StudentID = ?",
            (sid,)
        )
        record = cursor.fetchone()
        if record:
            with st.form("update"):
                gender = st.text_input("Gender", record[1])
                hours = st.number_input(
                    "Hours Studied", 0, 24, int(record[2])
                )
                attendance = st.number_input(
                    "Attendance", 0.0, 100.0, float(record[3])
                )
                score = st.number_input(
                    "Exam Score", 0.0, 100.0, float(record[4])
                )
                submit = st.form_submit_button("Update")
            if submit:
                cursor.execute("""
                UPDATE student
                SET Gender=?, Hours_Studied=?, Attendance=?, Exam_Score=?
                WHERE StudentID=?
                """, (gender, hours, attendance, score, sid))
                conn.commit()
                st.success("Record updated successfully.")
        elif sid:
            st.error("Student ID not found.")
# Delete: Remove student
elif choice == "Delete Student":
    st.subheader("Delete Student Record")
    sid = st.text_input("Enter Student ID to delete")
    if st.button("Delete"):
        cursor.execute(
            "DELETE FROM student WHERE StudentID = ?", (sid,)
        )
        conn.commit()
        if cursor.rowcount > 0:
            st.success("Student deleted successfully.")
        else:
            st.error("Student ID not found.")
# Search: Find student
elif choice == "Search Student":
    st.subheader("Search Student")
    sid = st.text_input("Enter Student ID")
    if st.button("Search"):
        result = pd.read_sql_query(
            "SELECT " + student_columns + " FROM student WHERE StudentID = ?",
            conn,
            params=(sid,)
        )
        if not result.empty:
            st.dataframe(result)
        else:
            st.error("Student not found.")
# Display updated database
st.subheader("Updated Student Database")
updated_records = pd.read_sql_query(
"SELECT " + student_columns + " FROM student", conn
)
st.dataframe(updated_records)
st.write("Total Students:", len(updated_records))
conn.close()
