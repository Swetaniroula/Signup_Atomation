 Signup Automation Script

## Prerequisites
- Python 3.8+
- Google Chrome browser

## Installation
pip install -r ../requirements.txt

## Configuration
Copy `.env.example` (repo root) to `.env` and set the test account values. `.env` is
gitignored; do not commit credentials or test data to the repository.

| Variable | Required | Purpose |
| --- | --- | --- |
| `SIGNUP_BASE_URL` | no | Target site, defaults to the staging URL |
| `SIGNUP_EMAIL` | yes | Signup email |
| `SIGNUP_PASSWORD` | yes | Signup password |
| `SIGNUP_PHONE` | yes | Signup phone number |
| `AGENCY_EMAIL` | no | Agency email, defaults to `SIGNUP_EMAIL` |
| `UPLOAD_FILE_PATH` | yes | Absolute path to the document to upload |

## How to Run
python sign_automation.py

## Notes
- OTP requires manual input in terminal
- Script automates all other steps fully

## Environment
- Python 3.11
- Selenium 4.x
- ChromeDriver (auto-managed)
