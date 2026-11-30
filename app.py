
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

import gspread
from flask import Flask, request, render_template_string
from num2words import num2words
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
WORKSHEET_NAME = os.getenv("WORKSHEET_NAME", "Addition Log")
CREDENTIALS_FILE = os.getenv(
    "GOOGLE_APPLICATION_CREDENTIALS",
    "credentials.json"
)

TIME_ZONE = ZoneInfo("America/Los_Angeles")


# Convert numbers into English words
def number_to_words(number):
    number = Decimal(str(number))

    if number == number.to_integral_value():
        return num2words(int(number), lang="en").capitalize()

    sign = "negative " if number < 0 else ""

    absolute_number = abs(number)
    integer_part = int(absolute_number)
    decimal_part = format(absolute_number, "f").split(".")[1]

    integer_words = num2words(integer_part, lang="en")

    decimal_words = " ".join(
        num2words(int(digit), lang="en")
        for digit in decimal_part
    )

    return (
        sign + integer_words + " point " + decimal_words
    ).capitalize()


# Connect to Google Sheets
def connect_to_google_sheet():
    if not SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID is missing in .env")

    gc = gspread.service_account(filename=CREDENTIALS_FILE)

    spreadsheet = gc.open_by_key(SPREADSHEET_ID)

    try:
        worksheet = spreadsheet.worksheet(WORKSHEET_NAME)

    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(
            title=WORKSHEET_NAME,
            rows=1000,
            cols=7
        )

    if not worksheet.acell("A1").value:
        worksheet.append_row([
            "Time",
            "Date",
            "First Number",
            "Second Number",
            "Addition Result",
            "Result in Words",
            "Client IP Address"
        ])

    return worksheet


# Get client IP address
def get_client_ip():
    return request.remote_addr or "Unknown"


# HTML application interface
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Google Addition Logger</title>

    <style>
        body {
            font-family: Arial;
            background: #f0f2f5;
            padding: 40px;
        }

        .container {
            max-width: 500px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 3px 12px #ccc;
        }

        h2 {
            text-align: center;
            color: #174ea6;
        }

        input {
            width: 95%;
            padding: 12px;
            margin: 10px 0 20px;
            font-size: 16px;
        }

        button {
            width: 100%;
            padding: 14px;
            background: #174ea6;
            color: white;
            border: none;
            font-size: 17px;
            cursor: pointer;
        }

        .message {
            margin-top: 20px;
            padding: 15px;
            background: #e8f5e9;
            border-radius: 6px;
        }

        .error {
            background: #ffebee;
        }
    </style>
</head>

<body>

<div class="container">
    <h2>Python Addition Logger</h2>

    <form method="POST">

        <label>First Number:</label>
        <input type="number" step="any"
               name="first" required>

        <label>Second Number:</label>
        <input type="number" step="any"
               name="second" required>

        <button type="submit">
            Calculate and Save to Google Sheets
        </button>

    </form>

    {% if result is not none %}

    <div class="message">

        <h3>Calculation Result</h3>

        <p>First Number: {{ first }}</p>
        <p>Second Number: {{ second }}</p>
        <p>Result: <strong>{{ result }}</strong></p>
        <p>Result in Words: {{ words }}</p>
        <p>Client IP: {{ ip }}</p>
        <p>{{ message }}</p>

    </div>

    {% endif %}

    {% if error %}

    <div class="message error">
        {{ error }}
    </div>

    {% endif %}

</div>

</body>
</html>
"""


# Main application route
@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    first = None
    second = None
    words = None
    ip = None
    message = None
    error = None

    if request.method == "POST":

        try:
            first = Decimal(request.form["first"])
            second = Decimal(request.form["second"])

            if not first.is_finite() or not second.is_finite():
                raise ValueError("Please enter finite numbers.")

            result = first + second

            words = number_to_words(result)

            now = datetime.now(TIME_ZONE)

            current_time = now.strftime("%H:%M:%S")
            current_date = now.strftime("%Y-%m-%d")

            ip = get_client_ip()

            worksheet = connect_to_google_sheet()

            row = [
                current_time,
                current_date,
                str(first),
                str(second),
                str(result),
                words,
                ip
            ]

            worksheet.append_row(
                row,
                value_input_option="RAW"
            )

            message = "Successfully saved to Google Sheets!"

        except (InvalidOperation, ValueError) as e:
            error = str(e)

        except Exception as e:
            app.logger.exception("Failed to save calculation")
            error = "Unable to save to Google Sheets. Check configuration."

    return render_template_string(
        HTML_PAGE,
        result=result,
        first=first,
        second=second,
        words=words,
        ip=ip,
        message=message,
        error=error
    )


# Run Flask application
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
