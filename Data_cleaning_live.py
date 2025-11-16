import streamlit as st
import pandas as pd
import numpy as np

# ----------------------
# Detailed Dark Theme CSS
# Modify the hex values below to change colors
# ----------------------

# Main color variables (change these)
APP_BG = "#222831"            # Background of main app
SIDEBAR_BG = "#00ADB5"        # Sidebar background
TEXT_COLOR = "#EEEEEE"        # Main text color
BUTTON_BG = "#00ADB5"         # Button background
BUTTON_TEXT = "#ffffff"       # Button text color
TABLE_HEADER_BG = "#1f2630"   # Table header background
TABLE_HEADER_TEXT = "#d7dbe0" # Table header text color
MARKDOWN_TEXT = "#00ADB5"     # Markdown/text color
HIGHLIGHT_BG = "#bbc5d7"      # Optional highlighted sections (if you want)
HIGHLIGHT_TEXT = "#ffcc00"    # Optional highlight text color

# New variable for dropdown/selectbox and other widget labels
FORM_LABEL_COLOR = "#00ADB5"  # Text above dropdowns, multiselects, sliders, inputs

# CSS code using the variables
DARK_CSS = f"""
<style>
    /* Main app background and text */
    .stApp {{
        background-color: {APP_BG};
        color: {TEXT_COLOR};
    }}

    /* Sidebar */
    .stSidebar {{
        background-color: {SIDEBAR_BG};
    }}

    /* Buttons */
    .stButton>button {{
        background-color: {BUTTON_BG};
        color: {BUTTON_TEXT};
    }}

    /* Dataframe header */
    .dataframe thead th {{
        background-color: {TABLE_HEADER_BG};
        color: {TABLE_HEADER_TEXT};
    }}

    /* Markdown / normal text */
    .stMarkdown>div p {{
        color: {MARKDOWN_TEXT};
    }}

    /* Optional: highlighted sections */
    .highlight {{
        background-color: {HIGHLIGHT_BG};
        color: {HIGHLIGHT_TEXT};
        padding: 5px;
        border-radius: 4px;
    }}

    /* Form labels (selectbox, multiselect, slider, text_input, text_area, number_input) */
    .stSelectbox label,
    .stCheckbox label,
    .stMultiselect label,
    .stSlider label,
    .stNumberInput label,
    .stTextInput label,
    .stTextArea label {{
        color: {FORM_LABEL_COLOR};
        font-weight: bold;
    }}

    /* Style Streamlit download buttons */
    div.stDownloadButton>button {{
        background-color: #00ADB5;  /* button background */
        color: #222831;              /* button text */
        font-weight: bold;
    }}
</style>
"""

st.set_page_config(page_title="Data Cleaning App", layout="wide")
st.markdown(DARK_CSS, unsafe_allow_html=True)

###################### Sidebar - File Upload #########################
# Sidebar logo
st.sidebar.image("myLogo.png", width='stretch')

###################### File Upload #########################
st.sidebar.title("Upload Dataset")
uploaded_file = st.sidebar.file_uploader("CSV or Excel file", type=['csv', 'xls', 'xlsx'])

# Load dataset only if it's not already in session_state
if uploaded_file is not None and 'df' not in st.session_state:
    try:
        if uploaded_file.name.endswith('.csv'):
            sep_choice = st.sidebar.radio("CSV separator", [",", ";"], index=0)
            st.session_state.df = pd.read_csv(uploaded_file, sep=sep_choice)
        else:
            st.session_state.df = pd.read_excel(uploaded_file)
        st.sidebar.success(f"Loaded {uploaded_file.name} ({st.session_state.df.shape[0]} rows, {st.session_state.df.shape[1]} columns)")
    except Exception as e:
        st.sidebar.error(f"Error loading file: {e}")

# Get dataframe from session_state
df = st.session_state.get('df', None)

########################## Main Page #############################

st.title("🧼Data Cleaning App🧼")
st.write("Note: Use the sidebar to upload one dataset.")

############## Tabs ##################

tabs = st.tabs([
    "1. Inspect Dataset",
    "2. Handle Duplicate Rows",
    "3. Clean Columns",
    "4. Handle Missing Values",
    "5. Clean Text Columns",
    "6. Verify Dataset",
    "7. Save Dataset"
])

################## Step 1: Inspect ##################
with tabs[0]:
    st.header("Step 1: Inspect Dataset")
    if df is None:
        st.info("Upload a dataset to begin.")
    else:
        st.subheader("Dataset Preview")
        st.dataframe(df.head(10))
        st.subheader("Columns & Data Types")
        st.dataframe(pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes}))
        st.subheader("Missing Values per Column")
        st.dataframe(pd.DataFrame({"Column": df.columns, "Missing Count": df.isnull().sum().values}))
        st.subheader("Duplicate Rows")
        st.write(f"Total duplicate rows: {df.duplicated().sum()}")

################## Step 2: Handle Duplicate Rows ##################
with tabs[1]:
    st.header("Step 2: Handle Duplicate Rows")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        # Show duplicates
        duplicate_count = df.duplicated().sum()
        st.write(f"Total duplicate rows: {duplicate_count}")
        if duplicate_count > 0:
            st.subheader("Preview of duplicate rows")
            st.dataframe(df[df.duplicated(keep=False)].head(10))
            
            remove_option = st.selectbox("Choose how to handle duplicate rows",
                ["Skip", "Keep First (remove others)", "Keep Last (remove others)", "Remove All Duplicates"]
            )
            
            if st.button("Apply Duplicate Handling"):
                if remove_option == "Keep First (remove others)":
                    df = df.drop_duplicates(keep='first')
                elif remove_option == "Keep Last (remove others)":
                    df = df.drop_duplicates(keep='last')
                elif remove_option == "Remove All Duplicates":
                    df = df.drop_duplicates(keep=False)
                
                st.session_state.df = df
                st.success(f"Duplicate rows handled: {remove_option}")
                st.write(f"Remaining duplicate rows: {df.duplicated().sum()}")
                st.dataframe(df.head(10))
        else:
            st.write("No duplicate rows detected.")

################## Step 3: Clean Columns ##################
with tabs[2]:
    st.header("Step 2: Change Data Types & Remove Symbols")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        st.subheader("Dataset Preview")
        st.dataframe(pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes}))
        st.dataframe(df.head(10))

        col = st.selectbox("Select column", df.columns)
        target_type = st.selectbox("Target data type", ["int", "float", "datetime"])
        remove_symbols_option = st.selectbox("Remove symbols?", ["No", "Yes"], index=0)

        if st.button("Apply Cleaning"):
            try:
                if remove_symbols_option == "Yes":
                    df[col] = df[col].replace(r'[^\d\.-]', '', regex=True)
                if target_type == "int":
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
                elif target_type == "float":
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                elif target_type == "datetime":
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                st.session_state.df = df
                st.success(f"Column '{col}' cleaned and converted.")
                st.dataframe(pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes}))
                st.dataframe(df.head(10))
            except Exception as e:
                st.error(f"Failed: {e}")

################## Step 4: Handle Missing Values ##################
with tabs[3]:
    st.header("Step 3: Handle Missing Values")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        st.dataframe(df.head(10))
        st.dataframe(pd.DataFrame({"Column": df.columns,
                                   "Missing Count": df.isnull().sum().values,
                                   "Data Type": df.dtypes}))
        missing_cols = df.columns[df.isnull().sum() > 0].tolist()
        if not missing_cols:
            st.write("No missing values detected.")
        else:
            for col in missing_cols:
                st.write(f"Column: {col}, Missing Count: {df[col].isnull().sum()}")
                col_type = df[col].dtype

                if np.issubdtype(col_type, np.number):
                    # Numeric options
                    option = st.selectbox(f"Numeric missing handling for {col}",
                                          ["Skip", "Fill Mean", "Interpolate", "Drop Rows"], key=col)
                    if st.button(f"Apply for {col}", key=f"apply_{col}"):
                        if option == "Fill Mean":
                            df[col] = df[col].fillna(df[col].mean())
                        elif option == "Interpolate":
                            df[col] = df[col].interpolate(method='linear')
                        elif option == "Drop Rows":
                            df = df.dropna(subset=[col])
                        st.session_state.df = df
                        st.success(f"Missing values handled for {col}")
                        st.write(f"Column: {col}, Missing Count: {df[col].isnull().sum()}")
                        st.dataframe(df.head(10))
                        st.dataframe(pd.DataFrame({"Column": df.columns, "Missing Count": df.isnull().sum().values, "Data Type": df.dtypes}))
                elif np.issubdtype(col_type, np.datetime64):
                    # Datetime options
                    option = st.selectbox(f"Datetime missing handling for {col}",
                                          ["Skip", "Forward/Backward Fill", "Drop Rows"], key=f"{col}_dt")
                    if st.button(f"Apply for {col}", key=f"apply_dt_{col}"):
                        if option == "Forward/Backward Fill":
                            df[col] = df[col].ffill().bfill()
                        elif option == "Drop Rows":
                            df = df.dropna(subset=[col])
                        st.session_state.df = df
                        st.success(f"Missing values handled for {col}")
                        st.write(f"Column: {col}, Missing Count: {df[col].isnull().sum()}")
                        st.dataframe(df.head(10))
                        st.dataframe(pd.DataFrame({"Column": df.columns, "Missing Count": df.isnull().sum().values, "Data Type": df.dtypes}))
                else:
                    # Categorical options
                    option = st.selectbox(f"Categorical missing handling for {col}",
                                          ["Skip", "Fill Placeholder", "Drop Rows"], key=f"{col}_cat")
                    if st.button(f"Apply for {col}", key=f"apply_cat_{col}"):
                        if option == "Fill Placeholder":
                            df[col] = df[col].fillna("Unknown")
                        elif option == "Drop Rows":
                            df = df.dropna(subset=[col])
                        st.session_state.df = df
                        st.success(f"Missing values handled for {col}")
                        st.write(f"Column: {col}, Missing Count: {df[col].isnull().sum()}")
                        st.dataframe(df.head(10))
                        st.dataframe(pd.DataFrame({"Column": df.columns, "Missing Count": df.isnull().sum().values, "Data Type": df.dtypes}))

################## Step 5: Clean Text Columns ##################
with tabs[4]:
    st.header("Step 4: Clean Text Columns")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        st.dataframe(df.head(10))
        text_cols = df.select_dtypes(include='object').columns.tolist()
        for col in text_cols:
            st.write(f"Column: {col}")
            trim_option = st.selectbox(f"Trim spaces?", ["No", "Yes"], index=0, key=f"trim_{col}")
            casing = st.selectbox(f"Casing", ["Skip", "lowercase", "uppercase", "title case"], key=f"case_{col}")

            if st.button(f"Apply Text Cleaning for {col}", key=f"text_clean_{col}"):
                if trim_option == "Yes":
                    df[col] = df[col].str.strip()
                if casing == "lowercase":
                    df[col] = df[col].str.lower()
                elif casing == "uppercase":
                    df[col] = df[col].str.upper()
                elif casing == "title case":
                    df[col] = df[col].str.title()
                st.session_state.df = df
                st.success(f"Text cleaning applied for {col}")
                st.dataframe(df.head(10))

################## Step 6: Verify ##################
with tabs[5]:
    st.header("Step 6: Verify Dataset")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        st.subheader("Preview")
        st.dataframe(df.head(10))
        st.dataframe(df.tail(10))
        st.subheader("Data Types")
        st.dataframe(df.dtypes)
        st.subheader("Missing Values")
        st.dataframe(pd.DataFrame({"Column": df.columns, "Missing Count": df.isnull().sum().values}))
        st.subheader("Duplicate Rows")
        st.write(f"Total duplicate rows: {df.duplicated().sum()}")

################### Step 7: Save / Download Dataset ##################
with tabs[6]:
    st.header("Step 7: Save / Download Dataset")
    if df is None:
        st.info("Upload a dataset first.")
    else:
        st.subheader("Final Preview")
        st.dataframe(df.head(10))

        file_type = st.selectbox("Save as", ["CSV", "Excel"])
        filename = st.text_input("Filename (without extension)", "cleaned_data")

        if file_type == "CSV":
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label=f"Download {filename}.csv",
                data=csv_data,
                file_name=f"{filename}.csv",
                mime="text/csv",
                key="download_csv"
            )
        else:
            from io import BytesIO
            output = BytesIO()
            df.to_excel(output, index=False)
            st.download_button(
                label=f"Download {filename}.xlsx",
                data=output.getvalue(),
                file_name=f"{filename}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_excel"
            )

        st.success("Click the button above to download your cleaned dataset.")