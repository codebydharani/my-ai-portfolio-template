import streamlit as st
import pdfplumber

st.title("AI Invoice Extraction")
st.write("Upload an invoice PDF to extract its text.")

uploaded_file = st.file_uploader(
    "Upload Invoice",
    type=["pdf"]
)

if uploaded_file is not None:
    with pdfplumber.open(uploaded_file) as pdf:
        invoice_text = ""

        for page in pdf.pages:
            invoice_text += page.extract_text() or ""

    st.subheader("Extracted Invoice Text")
    st.text_area("Invoice Content", invoice_text, height=300)
