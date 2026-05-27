import gspread
from google.oauth2.service_account import Credentials
from fpdf import FPDF
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os

# ============================================================
#   SETTINGS — change these per client
# ============================================================
YOUR_EMAIL        = ""
YOUR_APP_PASSWORD = ""
SHEET_NAME        = ""
COMPANY_NAME      = ""
# ============================================================

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_sheet_data():
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1
    return sheet.get_all_records()

def create_invoice(client_name, item, quantity, unit_price):
    total = quantity * unit_price

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 15, COMPANY_NAME, ln=True, align="C")

    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, "INVOICE", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Bill To: {client_name}", ln=True)
    pdf.ln(5)

    pdf.set_fill_color(230, 230, 230)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(90, 10, "Item", border=1, fill=True)
    pdf.cell(30, 10, "Qty", border=1, fill=True, align="C")
    pdf.cell(35, 10, "Unit Price", border=1, fill=True, align="C")
    pdf.cell(35, 10, "Total", border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(90, 10, item, border=1)
    pdf.cell(30, 10, str(quantity), border=1, align="C")
    pdf.cell(35, 10, f"Rs {unit_price:,}", border=1, align="C")
    pdf.cell(35, 10, f"Rs {total:,}", border=1, align="C")
    pdf.ln(15)

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, f"Total Amount Due: Rs {total:,}", ln=True, align="R")

    filename = f"invoice_{client_name.replace(' ', '_')}.pdf"
    pdf.output(filename)
    return filename, total

def send_invoice(client_name, email, filename, total):
    msg = MIMEMultipart()
    msg["From"]    = YOUR_EMAIL
    msg["To"]      = email
    msg["Subject"] = f"Invoice from {COMPANY_NAME}"

    body = f"""Dear {client_name},

Please find your invoice attached for the amount of Rs {total:,}.

Thank you for your business.

Regards,
{COMPANY_NAME}"""

    msg.attach(MIMEText(body, "plain"))

    with open(filename, "rb") as f:
        attachment = MIMEBase("application", "octet-stream")
        attachment.set_payload(f.read())
        encoders.encode_base64(attachment)
        attachment.add_header("Content-Disposition", f"attachment; filename={filename}")
        msg.attach(attachment)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(YOUR_EMAIL, YOUR_APP_PASSWORD)
        server.sendmail(YOUR_EMAIL, email, msg.as_string())

    os.remove(filename)
    print(f"Invoice sent to {client_name} at {email} — Total: Rs {total:,}")

def run():
    print("Starting invoice generator...")
    rows = get_sheet_data()

    for row in rows:
        client_name = row["Client Name"]
        item        = row["Item"]
        quantity    = int(row["Quantity"])
        unit_price  = int(row["Unit Price"])
        email       = row["Email"]

        filename, total = create_invoice(client_name, item, quantity, unit_price)
        send_invoice(client_name, email, filename, total)

    print("All invoices sent!")

run()