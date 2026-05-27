# pdf-invoice-generator

Reads client order data from Google Sheets, generates a professional
PDF invoice per row with auto-calculated totals, and emails each one
as an attachment — fully automated.

Built for freelancers and small service businesses that invoice clients
regularly and want to eliminate manual document creation.

## how it works
Google Sheets → Python → PDF generation (fpdf2) → Gmail SMTP → client inbox
1. Authenticates with Google Sheets API via service account
2. Reads each row as a client order
3. Generates a formatted PDF invoice with calculated totals
4. Emails PDF as attachment to the client email in that row

## tech

| layer | tool |
|---|---|
| language | Python 3.12 |
| sheet integration | gspread + google-auth |
| PDF generation | fpdf2 |
| delivery | Gmail SMTP — SSL port 465 |

## configuration

```python
YOUR_EMAIL        = ""  # Gmail address
YOUR_APP_PASSWORD = ""  # Gmail App Password
SHEET_NAME        = ""  # Google Sheet name
COMPANY_NAME      = ""  # Your business name on invoice
```

## sheet format

| Client Name | Item | Quantity | Unit Price | Email |
|---|---|---|---|---|
| James Miller | Website Design | 1 | 500 | james@example.com |

## setup

```bash
git clone https://github.com/aayanzahid01/pdf-invoice-generator
pip install gspread google-auth fpdf2
```

Add `credentials.json`, fill settings block, run:

```bash
python invoice_sender.py
```

## notes
- `credentials.json` not included — generate from Google Cloud Console
- Currency symbol configurable in script
