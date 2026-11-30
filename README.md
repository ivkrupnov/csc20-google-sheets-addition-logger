# CSC 20 - Google Sheets Addition Logger

A Python Flask application that adds two numbers, converts the result into English words, and saves the calculation to Google Sheets using Google Cloud service account authentication.

## Project files

- [`app.py`](app.py): actual local application source.
- [`requirements.txt`](requirements.txt): actual local dependency list, without version pins.
- [Submission PDF](docs/CSC20_Google_Sheets_Addition_Logger_Submission.pdf): project description, screenshots, complete source listing, and dependencies. The PDF also embeds copies of `app.py` and `requirements.txt`.
- [`docs/screenshots/`](docs/screenshots/): original application and spreadsheet screenshots from the assignment conversation.
- [`.env.example`](.env.example): configuration template with placeholder values.

The source was copied from the working local project, not reconstructed. It matches the Python code in the earlier assignment conversation except for blank lines.

## Setup

Use Python 3.9 or newer with the `America/Los_Angeles` time zone available.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

1. Create a Google Cloud service account and enable the Google Sheets API for its project.
2. Download a JSON key for that service account and keep it locally as `credentials.json` in the project folder.
3. Create or choose a Google spreadsheet and share it with the service account's email address as an **Editor**.
4. Copy `.env.example` to `.env` and replace `your_spreadsheet_id_here` with the ID from the spreadsheet URL. The worksheet defaults to `Addition Log`.

The application reads these settings:

| Variable | Purpose | Default |
| --- | --- | --- |
| `SPREADSHEET_ID` | Spreadsheet ID from its URL | Required |
| `WORKSHEET_NAME` | Worksheet title | `Addition Log` |
| `GOOGLE_APPLICATION_CREDENTIALS` | Local path to the service account JSON key | `credentials.json` |

## Run

From the project folder, with the virtual environment activated:

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000), enter two finite numbers, and choose **Calculate and Save to Google Sheets**.

The application creates the worksheet if it is missing, adds headers when its first cell is empty, and appends these seven fields:

1. Time
2. Date
3. First Number
4. Second Number
5. Addition Result
6. Result in Words
7. Client IP Address

Arithmetic uses `Decimal`. Date and time use `America/Los_Angeles`. The Flask server runs locally on `127.0.0.1:5000` with debug mode disabled.

## Recorded test evidence

The supplied screenshots document this successful calculation:

| Field | Recorded value |
| --- | --- |
| First number | 25 |
| Second number | 35 |
| Sum | 60 |
| Result in words | Sixty |
| Client IP | 127.0.0.1 |
| Logged date | 2026-11-29 |
| Logged time | 23:43:37 |

The application displays **Successfully saved to Google Sheets!**, and the spreadsheet shows the matching row. These are prior test screenshots; preparing this repository did not perform another write to Google Sheets.

### Application

![Successful Flask application](docs/screenshots/application.png)

### Spreadsheet

![Matching Google Sheets row](docs/screenshots/spreadsheet.png)

## Private local files

`credentials.json`, `.env`, and `.venv` are excluded from version control and are not included in the submission PDF. Configure your own credentials locally before running the application. `.env.example` contains placeholders only.

The PDF is a consolidated submission package. The professor did not specify an exact submission format.
