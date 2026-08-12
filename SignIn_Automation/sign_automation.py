import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

SITE_URL = "https://authorized-partner.vercel.app/"
WAIT_TIMEOUT = 30

SELECT_FIRST_OPTION_SCRIPT = """
    var containers = document.querySelectorAll('[data-radix-popper-content-wrapper], [role="listbox"]');
    for (var i = 0; i < containers.length; i++) {
        var items = containers[i].querySelectorAll('[role="option"]');
        if (items.length > 0) { items[0].click(); return; }
    }
    var options = document.querySelectorAll('[role="option"]');
    if (options.length > 0) options[0].click();
"""

SELECT_FIRST_COUNTRY_SCRIPT = """
    var selectors = ['[data-radix-popper-content-wrapper]', '[role="listbox"]', '[data-state="open"]'];
    for (var i = 0; i < selectors.length; i++) {
        var el = document.querySelector(selectors[i]);
        if (el) {
            var items = el.querySelectorAll('[role="option"], li');
            if (items.length > 0) { items[0].click(); return; }
        }
    }
"""

SERVICES = [
    "Career Counseling",
    "Admission Applications",
    "Visa Processing",
    "Test Prepration",
]

SIGNUP_DATA = {
    "first_name": "Test",
    "last_name": "User",
    "email": "swetaniroula123+test101@gmail.com",
    "phone": "9822225555",
    "password": "Test@1234",
    "agency_name": "Test Agency",
    "role": "Manager",
    "agency_email": "swetaniroula123+test69@gmail.com",
    "agency_website": "www.testagency.com",
    "agency_address": "Kathmandu, Nepal",
    "students_per_year": "50",
    "focus": "Undergraduate admissions to Canada",
    "success_metric": "90",
    "registration_number": "REG-12345-TEST",
    "certification": "ICEF Certified Education Agent",
    "document_path": os.environ.get("SIGNUP_DOCUMENT_PATH", r"C:\Users\sweta\Downloads\test_document.pdf"),
}


def pause(seconds):
    """Indirection around time.sleep so waits can be stubbed out in tests."""
    time.sleep(seconds)


def create_driver():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    return driver


def find_first(driver, wait, xpaths, clickable=False):
    """Return the first element matching any of ``xpaths``, or None."""
    condition = EC.element_to_be_clickable if clickable else EC.presence_of_element_located
    for xpath in xpaths:
        try:
            return wait.until(condition((By.XPATH, xpath)))
        except Exception:
            continue
    return None


def require_first(driver, wait, xpaths, clickable=False):
    element = find_first(driver, wait, xpaths, clickable=clickable)
    if element is None:
        raise AssertionError("None of the expected elements were found: %s" % (xpaths,))
    return element


def open_site(driver, url=SITE_URL):
    driver.get(url)
    pause(3)


def accept_terms(driver, wait):
    get_started = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Get Started']"))
    )
    get_started.click()
    pause(2)

    checkbox = wait.until(EC.element_to_be_clickable((By.ID, "remember")))
    checkbox.click()
    pause(1)

    continue_btn = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Continue']"))
    )
    continue_btn.click()
    pause(2)


def click_next(driver, wait, scroll=False, js_click=False):
    next_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Next']")))
    if scroll:
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
    if js_click:
        driver.execute_script("arguments[0].click();", next_btn)
    else:
        next_btn.click()
    return next_btn


def fill_personal_details(driver, wait, data=SIGNUP_DATA):
    wait.until(EC.presence_of_element_located((By.ID, "_r_0_-form-item"))).send_keys(data["first_name"])
    driver.find_element(By.ID, "_r_1_-form-item").send_keys(data["last_name"])
    driver.find_element(By.ID, "_r_2_-form-item").send_keys(data["email"])
    driver.find_element(By.ID, "_r_4_-form-item").send_keys(data["phone"])
    driver.find_element(By.XPATH, "//input[@name='password']").send_keys(data["password"])
    driver.find_element(By.XPATH, "//input[@name='confirmPassword']").send_keys(data["password"])
    pause(1)

    click_next(driver, wait)
    pause(5)


def prompt_for_otp(email, input_fn=input):
    print("OTP has been sent to your email: %s" % email)
    return input_fn("Enter the 6-digit OTP: ").strip()


def enter_otp(driver, otp_code):
    otp_fields = driver.find_elements(By.XPATH, "//input[@maxlength='1']")
    if len(otp_fields) == 6:
        for field, digit in zip(otp_fields, otp_code):
            field.click()
            field.send_keys(digit)
            pause(0.3)
        return

    try:
        otp_field = driver.find_element(By.XPATH, "//input[@maxlength='6']")
        otp_field.click()
        otp_field.clear()
        otp_field.send_keys(otp_code)
    except Exception:
        driver.find_element(By.XPATH, "//input").send_keys(otp_code)


def click_verify(driver, wait):
    try:
        verify_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Verify')]"))
        )
    except Exception:
        return False
    driver.execute_script("arguments[0].click();", verify_btn)
    return True


def advance_after_otp(driver, wait):
    """Wait for the details step, falling back to clicking Next."""
    try:
        wait.until(EC.url_contains("step=details"))
        return True
    except Exception:
        pass

    try:
        click_next(driver, wait, js_click=True)
        pause(5)
        return True
    except Exception:
        return False


def select_first_dropdown_option(driver, wait):
    dropdown = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@role='combobox']")))
    driver.execute_script("arguments[0].scrollIntoView(true);", dropdown)
    pause(1)
    driver.execute_script("arguments[0].click();", dropdown)
    pause(2)
    driver.execute_script(SELECT_FIRST_OPTION_SCRIPT)
    pause(2)


def fill_agency_details(driver, wait, data=SIGNUP_DATA):
    agency_name = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//input[@placeholder='Enter Agency Name']"))
    )
    driver.execute_script("arguments[0].scrollIntoView();", agency_name)
    agency_name.click()
    agency_name.send_keys(data["agency_name"])

    fields = [
        ("//input[@placeholder='Enter Your Role in Agency']", data["role"]),
        ("//input[@placeholder='Enter Your Agency Email Address']", data["agency_email"]),
        ("//input[@placeholder='Enter Your Agency Website']", data["agency_website"]),
        ("//input[@placeholder='Enter Your Agency Address']", data["agency_address"]),
    ]
    for xpath, value in fields:
        element = driver.find_element(By.XPATH, xpath)
        element.click()
        element.send_keys(value)

    pause(1)
    select_first_dropdown_option(driver, wait)
    click_next(driver, wait, js_click=True)
    pause(3)


def select_services(driver, services=SERVICES):
    for service in services:
        driver.find_element(By.XPATH, "//label[normalize-space()='%s']" % service).click()
        pause(0.3)


def fill_professional_experience(driver, wait, data=SIGNUP_DATA):
    select_first_dropdown_option(driver, wait)

    students = require_first(
        driver,
        wait,
        [
            "//input[@placeholder='Enter an approximate number.']",
            "(//input[@type='number'])[1]",
        ],
    )
    students.click()
    students.send_keys(data["students_per_year"])

    focus = require_first(
        driver,
        wait,
        [
            "//input[@placeholder='E.g., Undergraduate admissions to Canada.']",
            "//input[@placeholder='E.g., Undergraduate admissions to Canada']",
        ],
    )
    focus.click()
    focus.send_keys(data["focus"])

    metrics = require_first(
        driver,
        wait,
        [
            "//input[@placeholder='E.g., 90%']",
            "//input[@placeholder='E.g., 90% ']",
            "(//input[@type='number'])[2]",
        ],
    )
    metrics.click()
    metrics.send_keys(data["success_metric"])

    select_services(driver)
    click_next(driver, wait, scroll=True, js_click=True)
    pause(3)


def select_first_country(driver, wait):
    try:
        countries_dropdown = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//div[contains(@class,'flex flex-wrap items-center gap-1')]")
            )
        )
    except Exception:
        return search_country(driver)

    driver.execute_script("arguments[0].click();", countries_dropdown)
    pause(2)

    options = driver.find_elements(By.XPATH, "//*[@role='option']")
    if options:
        driver.execute_script("arguments[0].click();", options[0])
    else:
        driver.execute_script(SELECT_FIRST_COUNTRY_SCRIPT)
    return True


def search_country(driver, country="Canada"):
    try:
        country_input = driver.find_element(
            By.XPATH,
            "//input[@placeholder='Search' or @placeholder='search' or @placeholder='Select country']",
        )
        country_input.send_keys(country)
        pause(1)
        driver.find_element(By.XPATH, "//*[@role='option']").click()
        return True
    except Exception:
        return False


def select_institution_type(driver, wait, keyword):
    xpaths = [
        "//button[@role='checkbox' and (following-sibling::*[contains(text(),'%s')] "
        "or preceding-sibling::*[contains(text(),'%s')])]" % (keyword, keyword),
        "//label[contains(text(),'%s')]//button | //button[contains(@aria-label,'%s')]" % (keyword, keyword),
    ]
    button = find_first(driver, wait, xpaths, clickable=True)
    if button is None:
        return False
    driver.execute_script("arguments[0].click();", button)
    return True


def upload_document(driver, path):
    file_input = driver.find_element(By.XPATH, "//input[@type='file']")
    file_input.send_keys(path)
    pause(2)


def fill_verification_preferences(driver, wait, data=SIGNUP_DATA):
    biz_reg = require_first(
        driver,
        wait,
        [
            "//input[@placeholder='Enter your registration number']",
            "//input[@placeholder='Enter Your Registration Number']",
        ],
    )
    biz_reg.click()
    biz_reg.send_keys(data["registration_number"])
    pause(1)

    select_first_country(driver, wait)
    pause(1)

    select_institution_type(driver, wait, "Universit")
    pause(0.5)
    select_institution_type(driver, wait, "College")
    pause(0.5)

    cert = wait.until(
        EC.presence_of_element_located(
            (By.XPATH, "//input[@placeholder='E.g., ICEF Certified Education Agent']")
        )
    )
    cert.click()
    cert.send_keys(data["certification"])
    pause(1)

    upload_document(driver, data["document_path"])


def submit_form(driver, wait):
    submit_btn = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Submit']"))
    )
    driver.execute_script("arguments[0].click();", submit_btn)
    pause(5)


def run_signup(driver, wait, data=SIGNUP_DATA, input_fn=input):
    open_site(driver)
    accept_terms(driver, wait)
    fill_personal_details(driver, wait, data)

    otp_code = prompt_for_otp(data["email"], input_fn=input_fn)
    pause(2)
    enter_otp(driver, otp_code)
    pause(2)
    click_verify(driver, wait)
    pause(5)
    advance_after_otp(driver, wait)
    pause(3)

    fill_agency_details(driver, wait, data)
    fill_professional_experience(driver, wait, data)
    fill_verification_preferences(driver, wait, data)
    submit_form(driver, wait)
    print("Signup process completed.")


def main():
    driver = create_driver()
    wait = WebDriverWait(driver, WAIT_TIMEOUT)
    try:
        run_signup(driver, wait)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
