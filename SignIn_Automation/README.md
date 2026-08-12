 Signup Automation Script

## Prerequisites
- Python 3.8+
- Google Chrome browser

## Installation
pip install selenium webdriver-manager

## How to Run
python sign_automation.py

The uploaded document path defaults to a Windows path and can be overridden with
the `SIGNUP_DOCUMENT_PATH` environment variable.

## Tests
Unit tests exercise the flow against a fake WebDriver, so no browser is needed:

    pip install -r ../requirements-dev.txt
    python -m pytest --cov=SignIn_Automation --cov-report=term-missing

## Test Data Used
- Email: swetaniroula123+testX@gmail.com
- Password: Test@1234
- Phone: 9800000000

## Notes
- OTP requires manual input in terminal
- Script automates all other steps fully

## Environment
- Python 3.11
- Selenium 4.x
- ChromeDriver (auto-managed)
- Windows 11