
import pandas as pd
import numpy as np
import re

class DataCleaner:

    def __init__(self, dataframe):
        self.df = dataframe.copy()
        self.cleaning_log = []

    def log(self, message):
        self.cleaning_log.append(message)
        print(message)

    # 1. Standardize column names
    def standardize_columns(self):
        old_columns = list(self.df.columns)

        self.df.columns = [
            re.sub(
                r"_+",
                "_",
                re.sub(
                    r"[^a-zA-Z0-9]+",
                    "_",
                    str(col).strip().lower()
                )
            ).strip("_")
            for col in self.df.columns
        ]

        self.log("Standardized column names.")

    # 2. Remove extra spaces from text
    def clean_text(self):
        for col in self.df.select_dtypes(include="object").columns:
            self.df[col] = self.df[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

            self.df[col] = self.df[col].replace(
                r"^\s*$", np.nan, regex=True
            )

        self.log("Removed unnecessary spaces from text.")

    # 3. Convert suitable columns to numeric
    def convert_numeric(self):
        for col in self.df.select_dtypes(include="object").columns:
            original = self.df[col]

            cleaned = original.astype("string").str.replace(
                ",", "", regex=False
            )

            converted = pd.to_numeric(cleaned, errors="coerce")

            valid_count = original.notna().sum()

            if valid_count > 0:
                ratio = converted.notna().sum() / valid_count

                if ratio >= 0.80:
                    self.df[col] = converted
                    self.log(f"Converted '{col}' to numeric.")

    # 4. Parse date columns
    def parse_dates(self):
        for col in self.df.select_dtypes(include="object").columns:

         if any(word in col.lower()
               for word in ["date", "time"]):

            converted = pd.to_datetime(
                self.df[col],
                errors="coerce",
                format="mixed",
                dayfirst=True
            )

            self.df[col] = converted

            self.log(
                f"Parsed date column: {col}"
            )


    # 5. Handle missing values
    def handle_missing_values(self):
        for col in self.df.columns:

            missing_count = self.df[col].isna().sum()

            if missing_count == 0:
                continue

            if pd.api.types.is_numeric_dtype(self.df[col]):

                if self.df[col].notna().any():
                    median_value = self.df[col].median()
                    self.df[col] = self.df[col].fillna(
                        median_value
                    )
                    self.log(
                        f"Filled {missing_count} missing values "
                        f"in '{col}' using median."
                    )

                else:
                    self.log(
                        f"Skipped '{col}': no numeric values available."
                    )

            elif pd.api.types.is_datetime64_any_dtype(
                self.df[col]
            ):
                self.log(
                    f"Kept {missing_count} invalid/missing dates "
                    f"in '{col}' as NaT."
                )

            else:
                mode_values = self.df[col].mode()

                fill_value = (
                    mode_values.iloc[0]
                    if not mode_values.empty
                    else "Unknown"
                )

                self.df[col] = self.df[col].fillna(
                    fill_value
                )

                self.log(
                    f"Filled {missing_count} missing values "
                    f"in '{col}' using '{fill_value}'."
                )

    # 6. Remove duplicate records
    def remove_duplicates(self):
        before = len(self.df)

        self.df = self.df.drop_duplicates()

        removed = before - len(self.df)

        self.log(f"Removed {removed} duplicate rows.")

    # 7. Generate cleaning report
    def generate_report(self, original_df):

        report = {
            "Original Rows": len(original_df),
            "Cleaned Rows": len(self.df),
            "Original Columns": len(original_df.columns),
            "Cleaned Columns": len(self.df.columns),
            "Duplicates Remaining": int(
                self.df.duplicated().sum()
            ),
            "Missing Values Remaining": int(
                self.df.isna().sum().sum()
            )
        }

        return report

    # 8. Run complete cleaning process
    def clean(self):

        original_df = self.df.copy()

        self.log("Starting data cleaning...")

        self.standardize_columns()
        self.clean_text()
        self.convert_numeric()
        self.parse_dates()
        self.handle_missing_values()
        self.remove_duplicates()

        self.log("Data cleaning completed successfully.")

        report = self.generate_report(original_df)

        return self.df, report, self.cleaning_log