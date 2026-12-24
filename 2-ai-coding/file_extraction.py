import streamlit as st
import pdfplumber

st.title("AI Invoice Extraction")
st.write("Upload an invoice PDF to extract its text.")

uploaded_file = st.file_uploader(
    "Upload Invoice",
    type=["pdf"]
)

if uploaded_file is not None:
    invoice_text = ""

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            invoice_text += (page.extract_text() or "") + "\n"

    if invoice_text.strip():
        st.subheader("Extracted Invoice Text")
        st.text_area("Invoice Content", invoice_text, height=300)
    else:
        st.warning(
            "No selectable text found. "
            "This PDF may be scanned or image-based."
        )
