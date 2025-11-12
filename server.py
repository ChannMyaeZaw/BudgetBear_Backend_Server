from flask import Flask, request, jsonify
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from dotenv import load_dotenv
import os
from datetime import datetime
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
CORS(app)

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_NAME = os.getenv("SENDER_NAME", "Budget Bear")

# Utility to build the HTML email
def build_email_html(name, start_date, end_date, summary_data):
    # You can copy your _buildEmailHtml from Flutter here and adapt Python f-strings
    total_income = summary_data.get("totalIncome", 0.0)
    total_expenses = summary_data.get("totalExpenses", 0.0)
    net_savings = summary_data.get("netSavings", 0.0)
    categories = summary_data.get("categories", {})
    daily_transactions = summary_data.get("dailyTransactions", [])

    # Build category rows
    category_rows = ""
    total_category = sum(categories.values()) if categories else 0
    for k, v in categories.items():
        percentage = (v / total_category * 100) if total_category > 0 else 0
        category_rows += f"""
        <tr>
            <td style="padding: 8px; border: 1px solid #ddd;">{k}</td>
            <td style="padding: 8px; border: 1px solid #ddd; text-align:right;">${v:.2f}</td>
            <td style="padding: 8px; border: 1px solid #ddd; text-align:right;">{percentage:.1f}%</td>
        </tr>
        """

    # Build transaction rows
    transaction_rows = ""
    for tx in daily_transactions[:50]:
        tx_date = tx.get("date", "")
        tx_category = tx.get("category", "Unknown")
        tx_note = tx.get("note", "-")
        tx_type = tx.get("type", "expense")
        tx_amount = tx.get("amount", 0.0)
        color = "#e74c3c" if tx_type == "expense" else "#27ae60"

        transaction_rows += f"""
        <tr>
            <td style="padding: 8px; border:1px solid #ddd;">{tx_date}</td>
            <td style="padding:8px; border:1px solid #ddd;">{tx_category}</td>
            <td style="padding:8px; border:1px solid #ddd;">{tx_note}</td>
            <td style="padding:8px; border:1px solid #ddd;">{'Expense' if tx_type=='expense' else 'Income'}</td>
            <td style="padding:8px; border:1px solid #ddd; text-align:right; color:{color}">${tx_amount:.2f}</td>
        </tr>
        """

    html = f"""
    <html>
    <body>
        <h1>🐻 Budget Bear</h1>
        <p>Hi {name}, here is your expense summary from {start_date} to {end_date}</p>
        <h2>Summary</h2>
        <p>Total Income: ${total_income:.2f}</p>
        <p>Total Expenses: ${total_expenses:.2f}</p>
        <p>Net Savings: ${net_savings:.2f}</p>

        <h3>Categories</h3>
        <table>{category_rows}</table>

        <h3>Recent Transactions</h3>
        <table>{transaction_rows}</table>
    </body>
    </html>
    """
    return html

@app.route('/send-email', methods=['POST'])
def send_email():
    try:
        data = request.get_json()
        to_email = data.get("to")
        subject = data.get("subject")
        content = data.get("content")

        if not SENDGRID_API_KEY or not SENDER_EMAIL:
            return jsonify({"error": "Server misconfigured."}), 500

        message = Mail(
            from_email=(SENDER_EMAIL, SENDER_NAME),
            to_emails=to_email,
            subject=subject,
            html_content=content
        )

        print(SENDGRID_API_KEY)

        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print(response.status_code)
        print(response.body)
        print(response.headers)

        return jsonify({"message": "Email sent successfully!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/')
def home():
    return "Budget Bear Email Server is running ✅"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

