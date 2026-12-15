📦 Inventory Reorder Advisor

An AI-powered inventory management application that identifies products requiring replenishment, calculates reorder quantities and generates supplier-wise purchase request emails.

1. Project Overview

Inventory Reorder Advisor helps businesses monitor stock levels and avoid stock shortages.

The application uses Python, Pandas, Streamlit and the Groq API to analyse inventory data, identify urgent reorder requirements and generate AI-assisted supplier emails.

2. Features

- Upload inventory data through CSV files.
- Validate required columns and inventory values.
- Calculate days of stock remaining.
- Calculate reorder quantities and costs using Pandas.
- Identify products that need reordering.
- Display an inventory dashboard.
- Highlight reorder urgency using colours.
- Generate supplier-wise reorder summaries.
- Generate AI-based inventory priority summaries.
- Generate supplier purchase request email drafts.
- Download reorder reports and supplier emails.

3. Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- CSV
- python-dotenv

4. Dataset Information

The application uses an inventory CSV dataset containing synthetic inventory records.

The dataset includes at least 70 product records.

Required columns:

- sku
- product_name
- supplier
- stock_on_hand
- avg_daily_sales
- lead_time_days
- unit_cost

5. AI Workflow

1. The user uploads an inventory CSV file.
2. Pandas validates and processes the inventory data.
3. The application calculates stock availability and reorder quantities.
4. Products requiring reorder are identified.
5. Products are grouped according to their suppliers.
6. The Groq AI model generates an inventory priority summary.
7. The AI generates professional supplier email wording.
8. Python inserts the exact calculated product quantities and costs into the email drafts.

Important: AI does not calculate or modify reorder quantities or costs. These values are calculated using Pandas.

6. AI Model and Prompts

Model Used: "openai/gpt-oss-120b"

API Provider: Groq API

The application uses two AI prompts:

1. Inventory Priority Summary – identifies urgent products, ranks them and provides recommendations.
2. Supplier Email Generation – creates professional purchase request email wording.

The prompts are maintained in the "prompts/" folder.

7. Installation and Setup

Install the required dependencies:

pip install -r requirements.txt

Create a ".env" file and add your Groq API key:

GROQ_API_KEY=your_groq_api_key

Never upload your actual API key to GitHub.

8. Run the Application

Execute the following command:

streamlit run app.py

Upload the inventory CSV file to start using the application.

9. Testing Results

The application was tested using synthetic inventory data.

Test| Description| Result
1| Valid CSV upload| PASS
2| 70+ inventory records| PASS
3| Reorder quantity calculation| PASS
4| Days of stock calculation| PASS
5| Reorder product identification| PASS
6| Supplier-wise grouping| PASS
7| AI priority summary| PASS
8| AI supplier email generation| PASS
9| Zero average daily sales| PASS
10| Negative stock validation| PASS

Test Summary: 10 tests recorded as passed.

Refer to "test-log.md" for the test details.

10. Prompt Improvement and Retesting

The original AI priority prompt generated a general inventory summary.

The prompt was improved to:

- Identify the three most urgent products.
- Rank products by urgency.
- Explain stock availability compared with supplier lead time.
- Provide a recommendation for the store manager.

The improved prompt was tested successfully and generated a more structured priority summary.

11. Responsible AI and Data Safety

- AI-generated supplier emails are drafts and must be reviewed before sending.
- Reorder quantities and costs are calculated using Pandas.
- Supplier-wise grouping is performed using Python.
- API keys are stored in environment variables or Streamlit Secrets.
- Synthetic inventory data is used for testing.
- No confidential supplier or customer information should be uploaded.

12. Project Structure

Inventory-Reorder-Advisor/
│
├── app.py
├── requirements.txt
├── README.md
├── test-log.md
├── .env.example
├── .gitignore
│
├── data/
│   └── inventory.csv
│
└── prompts/
    ├── supplier_email.txt
    └── priority_summary.txt

13. Live Application

Streamlit Community Cloud Link: To be added after deployment.

14. Conclusion

Inventory Reorder Advisor combines inventory analysis and generative AI to simplify stock monitoring and supplier communication.

It helps store managers identify products requiring replenishment, understand inventory urgency and prepare supplier purchase requests efficiently.