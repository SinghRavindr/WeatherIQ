import streamlit as st


# Download DataFrame as CSV
def download_csv(df, filename, label):

    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
        key=filename,
        on_click="ignore"
    )