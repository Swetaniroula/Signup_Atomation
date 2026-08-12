Signup Automation Script

Prerequisites
Python 3.8+
Google Chrome browser

Installation
pip install -r requirements.txt

Configuration
Copy .env.example to .env and fill in SIGNUP_EMAIL, SIGNUP_PASSWORD, SIGNUP_PHONE and
UPLOAD_FILE_PATH. .env is gitignored; credentials must never be committed.

How to Run
python SignIn_Automation/sign_automation.py

Notes
OTP requires manual input in terminal
Script automates all other steps fully

Environment
Python 3.11
Selenium 4.x
ChromeDriver (auto-managed)
