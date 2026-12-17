
import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from groq import Groq

# Load local environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Inventory Reorder Advisor",
    page_icon="📦",
    layout="wide"
)

# Application title
st.title("📦 Inventory Reorder Advisor")
st.write("AI-powered inventory monitoring and reorder management")

# Required CSV columns
REQUIRED_COLUMNS = [
    "sku",
    "product_name",
    "supplier",
    "stock_on_hand",
    "avg_daily_sales",
    "lead_time_days",
    "unit_cost"
]


# Get API key from Streamlit Secrets or local .env
def get_api_key():
    try:
        api_key = st.secrets["GROQ_API_KEY"]
        if api_key:
            return api_key
    except Exception:
        pass

    return os.getenv("GROQ_API_KEY")


# Validate uploaded CSV
def validate_data(df):
    if df.empty:
        return False, "The uploaded CSV file is empty."

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        return False, f"Missing columns: {', '.join(missing_columns)}"

    if df[REQUIRED_COLUMNS].isnull().any().any():
        return False, "The CSV contains empty values. Please correct them."

    if df["sku"].duplicated().any():
        return False, "Duplicate SKU values found. Each SKU must be unique."

    numeric_columns = [
        "stock_on_hand",
        "avg_daily_sales",
        "lead_time_days",
        "unit_cost"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[numeric_columns].isnull().any().any():
        return False, "Some numeric columns contain invalid values."

    if (df[numeric_columns] < 0).any().any():
        return False, "Negative values found. Please correct the inventory data."

    return True, "Data validation successful."


# Calculate urgency level
def get_urgency(days):
    if days <= 2:
        return "High"
    elif days <= 5:
        return "Medium"
    return "Low"


# Colour urgency rows
def color_urgency(row):
    if row["urgency"] == "High":
        color = "background-color: #FEE2E2"
    elif row["urgency"] == "Medium":
        color = "background-color: #FEF3C7"
    else:
        color = "background-color: #DCFCE7"

    return [color] * len(row)


# Create Groq client
def get_groq_client():
    api_key = get_api_key()

    if not api_key:
        st.error(
            "Groq API key not found. Add GROQ_API_KEY to your .env "
            "file or Streamlit Cloud Secrets."
        )
        return None

    return Groq(api_key=api_key)


# Check whether an error is a rate-limit error
def is_rate_limit_error(error):
    return (
        getattr(error, "status_code", None) == 429
        or "rate_limit_exceeded" in str(error).lower()
        or "rate limit" in str(error).lower()
    )


# Generate one shared email introduction using AI
def get_email_wording(client):
    fallback_wording = (
        "We hope you are doing well.\n\n"
        "We would like to place a purchase request for the "
        "following inventory items. Please review the details below."
        "\n\nThank you for your continued support."
    )

    if client is None:
        return fallback_wording, False

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional business email assistant."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Write a short, polite and professional "
                        "introduction and closing for a supplier "
                        "purchase request email. Do not include "
                        "product names, quantities, prices or numbers. "
                        "Return only the email wording."
                    )
                }
            ],
            temperature=0.3
        )

        return response.choices[0].message.content, True

    except Exception as error:
        if is_rate_limit_error(error):
            return fallback_wording, False

        return fallback_wording, False


# Upload CSV file
uploaded_file = st.file_uploader(
    "Upload your inventory CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        st.subheader("📋 Uploaded Inventory")
        st.dataframe(df.head(10), use_container_width=True)

        valid, message = validate_data(df)

        if not valid:
            st.error(message)
            st.stop()

        st.success(message)

        # Inventory calculations using Pandas
        df["days_of_stock_left"] = (
            df["stock_on_hand"]
            / df["avg_daily_sales"].replace(0, float("nan"))
        ).fillna(float("inf"))

        df["reorder_quantity"] = (
            df["avg_daily_sales"] * df["lead_time_days"]
            - df["stock_on_hand"]
        ).clip(lower=0)

        df["reorder_cost"] = (
            df["reorder_quantity"] * df["unit_cost"]
        )

        # Identify products that need reorder
        reorder_items = df[
            (df["avg_daily_sales"] > 0)
            & (df["days_of_stock_left"] < df["lead_time_days"])
            & (df["reorder_quantity"] > 0)
        ].copy()

        # Add urgency labels
        reorder_items["urgency"] = (
            reorder_items["days_of_stock_left"].apply(get_urgency)
        )

        healthy_count = len(df) - len(reorder_items)
        total_reorder_cost = reorder_items["reorder_cost"].sum()

        # Dashboard
        st.subheader("📊 Inventory Dashboard")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Products", len(df))
        col2.metric("Need Reorder", len(reorder_items))
        col3.metric("Healthy Products", healthy_count)
        col4.metric("Total Reorder Cost", f"₹{total_reorder_cost:,.2f}")

        # Complete inventory
        st.subheader("📦 Complete Inventory")
        st.dataframe(df, use_container_width=True)

        # Reorder recommendations
        st.subheader("🚨 Reorder Recommendations")

        if reorder_items.empty:
            st.success("All products have sufficient stock.")

        else:
            display_columns = [
                "sku",
                "product_name",
                "supplier",
                "stock_on_hand",
                "avg_daily_sales",
                "lead_time_days",
                "days_of_stock_left",
                "reorder_quantity",
                "unit_cost",
                "reorder_cost",
                "urgency"
            ]

            styled_reorder_items = (
                reorder_items[display_columns]
                .style.apply(color_urgency, axis=1)
            )

            st.dataframe(
                styled_reorder_items,
                use_container_width=True
            )

            st.caption(
                "Urgency colours: High (red), Medium (yellow), Low (green)."
            )

        # Download reorder list
        csv_data = reorder_items.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download Reorder List",
            data=csv_data,
            file_name="reorder_list.csv",
            mime="text/csv"
        )

        # Supplier summary
        st.subheader("🏢 Supplier-wise Reorder Summary")

        if reorder_items.empty:
            st.info("No supplier reorder summary available.")

        else:
            supplier_summary = (
                reorder_items.groupby("supplier")
                .agg(
                    total_products=("sku", "count"),
                    total_quantity=("reorder_quantity", "sum"),
                    total_cost=("reorder_cost", "sum")
                )
                .reset_index()
            )

            st.dataframe(
                supplier_summary,
                use_container_width=True
            )

        # AI priority summary
        st.subheader("🤖 AI Priority Summary")

        if st.button("Generate AI Priority Summary"):

            if reorder_items.empty:
                st.info("No products require reordering.")

            else:
                client = get_groq_client()

                if client:
                    try:
                        urgent_items = reorder_items.sort_values(
                            by="days_of_stock_left",
                            ascending=True
                        ).head(10)

                        priority_data = urgent_items[
                            [
                                "sku",
                                "product_name",
                                "supplier",
                                "stock_on_hand",
                                "avg_daily_sales",
                                "lead_time_days",
                                "days_of_stock_left",
                                "reorder_quantity"
                            ]
                        ].to_dict(orient="records")

                        prompt = f"""
                        You are an expert inventory management assistant.

                        Analyse the following inventory records:

                        {priority_data}

                        Instructions:
                        1. Identify the 3 most urgent products.
                        2. Rank them from highest to lowest urgency.
                        3. Explain why each product needs immediate attention.
                        4. Compare days of stock left with supplier lead time.
                        5. Use simple and clear business language.
                        6. Do not invent information.
                        7. Do not calculate or modify reorder quantities.
                        8. End with one short recommendation for the store manager.

                        Keep the response structured and concise.
                        """

                        response = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "You are an inventory management "
                                        "assistant. Explain inventory "
                                        "urgency clearly and accurately."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            temperature=0.3
                        )

                        st.success("AI Priority Summary")
                        st.write(response.choices[0].message.content)

                    except Exception as error:
                        if is_rate_limit_error(error):
                            st.warning(
                                "Groq API rate limit reached. "
                                "Please wait a minute before trying again."
                            )
                        else:
                            st.error(f"AI summary error: {error}")

        # Supplier-wise purchase request emails
        st.subheader("✉️ AI Supplier Purchase Request Emails")

        if reorder_items.empty:
            st.info("No supplier emails are required.")

        else:

            if st.button("Generate Supplier Emails"):

                client = get_groq_client()

                # Only ONE AI request for all suppliers
                email_wording, ai_used = get_email_wording(client)

                if ai_used:
                    st.success("AI email wording generated successfully.")
                else:
                    st.info(
                        "Using the professional email template. "
                        "AI is temporarily unavailable or rate-limited."
                    )

                generated_emails = []

                # Generate each supplier email using Python
                for supplier, group in reorder_items.groupby("supplier"):

                    product_details = ""

                    for _, row in group.iterrows():

                        product_details += (
                            f"\n- Product: {row['product_name']}"
                            f"\n  SKU: {row['sku']}"
                            f"\n  Reorder Quantity: "
                            f"{row['reorder_quantity']:g}"
                            f"\n  Unit Cost: "
                            f"₹{row['unit_cost']:,.2f}"
                            f"\n  Total Cost: "
                            f"₹{row['reorder_cost']:,.2f}\n"
                        )

                    supplier_total = group["reorder_cost"].sum()

                    email_body = f"""
Dear {supplier},

{email_wording}

Please find the purchase request details below:

{product_details}

Total Purchase Amount: ₹{supplier_total:,.2f}

Kindly review this purchase request and confirm the availability
and expected delivery date.

Regards,
Inventory Management Team

Note: This is an AI-assisted draft when AI wording is available.
Otherwise, a professional fallback template is used. Please review before sending.
"""

                    email_subject = f"Purchase Request - {supplier}"

                    generated_emails.append({
                        "supplier": supplier,
                        "subject": email_subject,
                        "body": email_body
                    })

                # Display and download emails
                if generated_emails:

                    st.success("Supplier emails generated successfully!")

                    for email in generated_emails:

                        with st.expander(
                            f"📧 {email['supplier']} - Purchase Request"
                        ):

                            st.write(
                                f"**Subject:** {email['subject']}"
                            )

                            st.text_area(
                                "Email Draft",
                                value=email["body"],
                                height=300,
                                key=f"email_{email['supplier']}"
                            )

                            st.download_button(
                                label="Download This Email",
                                data=email["body"],
                                file_name=(
                                    f"{email['supplier']}_purchase_request.txt"
                                ),
                                mime="text/plain",
                                key=f"download_{email['supplier']}"
                            )

                    # Download all supplier emails
                    all_emails = ""

                    for email in generated_emails:
                        all_emails += (
                            f"\n\n{'=' * 50}\n"
                            f"Supplier: {email['supplier']}\n"
                            f"Subject: {email['subject']}\n"
                            f"{'=' * 50}\n"
                            f"{email['body']}\n"
                        )

                    st.download_button(
                        label="⬇️ Download All Supplier Emails",
                        data=all_emails,
                        file_name="all_supplier_emails.txt",
                        mime="text/plain"
                    )

    except Exception as error:
        st.error(f"Unable to process the CSV file: {error}")

else:
    st.info("Please upload your inventory CSV file to get started.")
