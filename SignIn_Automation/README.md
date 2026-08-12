 Signup Automation Script

## Prerequisites
- Python 3.8+
- Google Chrome browser

## Installation
pip install selenium webdriver-manager

## How to Run
python signup_automation_script.py

## Test Data Used
- Email: swetaniroula123+testX@gmail.com
- Password: Test@1234
- Phone: 9800000000

## Configuration
Optional environment variables:
- `SIGNUP_EMAIL`, `SIGNUP_AGENCY_EMAIL` - addresses used in the form
- `SIGNUP_UPLOAD_FILE` - path to the document to upload (required for the upload step)
- `SIGNUP_WAIT_TIMEOUT` - explicit wait timeout in seconds (default 30)

## Notes
- OTP requires manual input in terminal; only 6 digits are accepted
- Script automates all other steps fully
- Failures are logged with the failing step, exit with a non-zero status, and write
  a `signup_failure.png` screenshot; the browser is always closed

## Environment
- Python 3.11
- Selenium 4.x
- ChromeDriver (auto-managed)
- Windows 11