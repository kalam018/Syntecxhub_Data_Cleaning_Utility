
import streamlit as st
import pandas as pd
import io

from src.data_cleaner import DataCleaner


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Data Cleaning Utility",
    page_icon="🧹",
    layout="wide"
)


# --------------------------------------------------
# 2. APPLICATION HEADER
# --------------------------------------------------

st.title("🧹 Data Cleaning Utility")

st.caption(
    "SYNTEXCHUB | Data Science Internship | Week 1"
)

st.markdown(
    "Upload your dataset to detect and handle missing values, "
    "convert data types, remove duplicates and standardize columns."
)


# --------------------------------------------------
# 3. FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"],
    key="dataset_uploader"
)


# Clear previous results when a different file is uploaded
if uploaded_file is not None:

    current_file = (
        uploaded_file.name,
        uploaded_file.size
    )

    if st.session_state.get("current_file") != current_file:

        st.session_state["current_file"] = current_file

        for key in ["cleaned_df", "report", "logs"]:
            st.session_state.pop(key, None)


# --------------------------------------------------
# 4. READ DATASET
# --------------------------------------------------

if uploaded_file is not None:

    try:

        if uploaded_file.name.lower().endswith(".csv"):

            df = pd.read_csv(uploaded_file)

        else:

            df = pd.read_excel(uploaded_file)

        st.success("Dataset uploaded successfully!")


        # --------------------------------------------------
        # 5. DUPLICATE DETECTION
        # --------------------------------------------------

        duplicate_count = int(df.duplicated().sum())

        st.write(
            "Duplicate rows:",
            duplicate_count
        )

        st.write(
            "Duplicate records:",
            df[df.duplicated(keep=False)]
        )


        # --------------------------------------------------
        # 6. ORIGINAL DATASET PREVIEW
        # --------------------------------------------------

        st.subheader("Original Dataset")

        st.dataframe(
            df.head(10),
            width="stretch"
        )


        # --------------------------------------------------
        # 7. ORIGINAL DATASET STATISTICS
        # --------------------------------------------------

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Total Rows",
                len(df)
            )

        with col2:

            st.metric(
                "Total Columns",
                len(df.columns)
            )

        with col3:

            st.metric(
                "Missing Values",
                int(df.isna().sum().sum())
            )


        # --------------------------------------------------
        # 8. DATA CLEANING
        # --------------------------------------------------

        st.subheader("Data Cleaning")

        if st.button(
            "Start Data Cleaning",
            type="primary"
        ):

            cleaner = DataCleaner(df)

            cleaned_df, report, logs = cleaner.clean()

            st.session_state["cleaned_df"] = cleaned_df

            st.session_state["report"] = report

            st.session_state["logs"] = logs


        # --------------------------------------------------
        # 9. DISPLAY CLEANING RESULTS
        # --------------------------------------------------

        if "cleaned_df" in st.session_state:

            cleaned_df = st.session_state["cleaned_df"]

            report = st.session_state["report"]

            logs = st.session_state["logs"]


            st.success(
                "Data cleaning completed successfully!"
            )


            # --------------------------------------------------
            # 10. CLEANING SUMMARY
            # --------------------------------------------------

            st.subheader("Cleaning Summary")

            c1, c2, c3 = st.columns(3)

            with c1:

                st.metric(
                    "Rows Before",
                    report["Original Rows"]
                )

            with c2:

                st.metric(
                    "Rows After",
                    report["Cleaned Rows"],
                    delta=(
                        report["Cleaned Rows"]
                        - report["Original Rows"]
                    )
                )

            with c3:

                st.metric(
                    "Missing Values Remaining",
                    report["Missing Values Remaining"]
                )


            # Additional duplicate statistics

            d1, d2 = st.columns(2)

            with d1:

                st.metric(
                    "Duplicates Detected",
                    duplicate_count
                )

            with d2:

                st.metric(
                    "Duplicates Remaining",
                    report["Duplicates Remaining"]
                )


            # --------------------------------------------------
            # 11. CLEANED DATASET
            # --------------------------------------------------

            st.subheader("Cleaned Dataset")

            st.dataframe(
                cleaned_df,
                width="stretch"
            )


            # --------------------------------------------------
            # 12. CLEANING LOG
            # --------------------------------------------------

            st.subheader("Cleaning Log")

            for message in logs:

                st.write("✓", message)


            # --------------------------------------------------
            # 13. CSV DOWNLOAD
            # --------------------------------------------------

            st.subheader("Download Cleaned Dataset")

            st.download_button(
                label="📥 Download Cleaned CSV",

                data=cleaned_df.to_csv(
                    index=False
                ).encode("utf-8"),

                file_name="cleaned_dataset.csv",

                mime="text/csv"
            )


            # --------------------------------------------------
            # 14. EXCEL DOWNLOAD
            # --------------------------------------------------

            excel_buffer = io.BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                cleaned_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Cleaned Data"
                )

            st.download_button(
                label="📊 Download Cleaned Excel",

                data=excel_buffer.getvalue(),

                file_name="cleaned_dataset.xlsx",

                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                )
            )


            # --------------------------------------------------
            # 15. CLEANING REPORT DOWNLOAD
            # --------------------------------------------------

            report_text = (
                "DATA CLEANING UTILITY - CLEANING REPORT\n"
                "SYNTEXCHUB DATA SCIENCE INTERNSHIP\n"
                "----------------------------------------\n\n"
                f"Original Rows: {report['Original Rows']}\n"
                f"Cleaned Rows: {report['Cleaned Rows']}\n"
                f"Original Columns: {report['Original Columns']}\n"
                f"Cleaned Columns: {report['Cleaned Columns']}\n"
                f"Duplicates Remaining: {report['Duplicates Remaining']}\n"
                f"Missing Values Remaining: "
                f"{report['Missing Values Remaining']}\n\n"
                "CLEANING ACTIVITIES\n"
                "----------------------------------------\n"
                + "\n".join(logs)
            )

            st.download_button(
                label="📄 Download Cleaning Report",

                data=report_text,

                file_name="cleaning_report.txt",

                mime="text/plain"
            )


    # --------------------------------------------------
    # 16. ERROR HANDLING
    # --------------------------------------------------

    except Exception as e:

        st.error(
            f"Error processing dataset: {e}"
        )


else:

    st.info(
        "Please upload a CSV or Excel dataset to get started."
    )
