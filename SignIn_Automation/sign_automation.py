import logging
import os
import sys
import time
from contextlib import contextmanager

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

SITE_URL = "https://authorized-partner.vercel.app/"
SIGNUP_EMAIL = os.environ.get("SIGNUP_EMAIL", "swetaniroula123+test101@gmail.com")
AGENCY_EMAIL = os.environ.get("SIGNUP_AGENCY_EMAIL", "swetaniroula123+test69@gmail.com")
UPLOAD_FILE = os.environ.get("SIGNUP_UPLOAD_FILE", "")
WAIT_TIMEOUT = int(os.environ.get("SIGNUP_WAIT_TIMEOUT", "30"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("signup")


class StepFailed(Exception):
    """A required step of the signup flow could not be completed."""


@contextmanager
def step(name):
    """Run a required step, attributing any failure to it."""
    log.info("step: %s", name)
    try:
        yield
    except StepFailed:
        raise
    except WebDriverException as exc:
        raise StepFailed(f"{name}: {type(exc).__name__}: {exc.msg or exc}") from exc


@contextmanager
def optional_step(name):
    """Run a step that is allowed to fail, but never fail silently."""
    log.info("optional step: %s", name)
    try:
        yield
    except WebDriverException as exc:
        log.warning("optional step skipped: %s: %s: %s", name, type(exc).__name__, exc.msg or exc)


def find_first(wait, locators, clickable=False, name=""):
    """Return the first element matching any locator, logging which fallback was used."""
    condition = EC.element_to_be_clickable if clickable else EC.presence_of_element_located
    errors = []
    for index, locator in enumerate(locators):
        try:
            element = wait.until(condition(locator))
        except WebDriverException as exc:
            errors.append(f"{locator}: {type(exc).__name__}")
            continue
        if index:
            log.warning("%s: matched fallback locator %s", name or "element", locator)
        return element
    raise StepFailed(f"{name or 'element'} not found; tried: {'; '.join(errors)}")


def fill(wait, locators, value, name, clickable=False):
    element = find_first(wait, locators, clickable=clickable, name=name)
    element.click()
    element.send_keys(value)
    return element


def click_js(driver, element):
    driver.execute_script("arguments[0].click();", element)


def select_first_option(driver, wait, name):
    """Open the visible combobox and pick its first option."""
    dropdown = find_first(wait, [(By.XPATH, "//button[@role='combobox']")], clickable=True, name=name)
    driver.execute_script("arguments[0].scrollIntoView(true);", dropdown)
    time.sleep(1)
    click_js(driver, dropdown)
    time.sleep(2)
    clicked = driver.execute_script("""
        var containers = document.querySelectorAll('[data-radix-popper-content-wrapper], [role="listbox"]');
        for (var i = 0; i < containers.length; i++) {
            var items = containers[i].querySelectorAll('[role="option"]');
            if (items.length > 0) { items[0].click(); return true; }
        }
        var options = document.querySelectorAll('[role="option"]');
        if (options.length > 0) { options[0].click(); return true; }
        return false;
    """)
    if not clicked:
        raise StepFailed(f"{name}: dropdown opened but no options were available")
    time.sleep(2)


def read_otp(attempts=3):
    """Prompt for a 6-digit OTP, rejecting input the site cannot accept."""
    for _ in range(attempts):
        try:
            otp = input("Enter the 6-digit OTP: ").strip()
        except EOFError as exc:
            raise StepFailed("no OTP provided (stdin closed); run the script interactively") from exc
        if len(otp) == 6 and otp.isdigit():
            return otp
        log.error("invalid OTP %r: expected exactly 6 digits", otp)
    raise StepFailed(f"no valid OTP entered after {attempts} attempts")


def enter_otp(driver, wait, otp):
    otp_fields = driver.find_elements(By.XPATH, "//input[@maxlength='1']")
    if len(otp_fields) == len(otp):
        for field, digit in zip(otp_fields, otp):
            field.click()
            field.send_keys(digit)
            time.sleep(0.3)
        return
    if otp_fields:
        log.warning("found %d single-digit OTP boxes, expected %d; using single-field entry",
                    len(otp_fields), len(otp))
    otp_field = find_first(wait, [
        (By.XPATH, "//input[@maxlength='6']"),
        (By.XPATH, "//input[@type='text']"),
    ], name="OTP field")
    otp_field.click()
    otp_field.clear()
    otp_field.send_keys(otp)


def resolve_upload_file():
    if not UPLOAD_FILE:
        raise StepFailed("set SIGNUP_UPLOAD_FILE to the document to upload")
    path = os.path.abspath(os.path.expanduser(UPLOAD_FILE))
    if not os.path.isfile(path):
        raise StepFailed(f"upload file does not exist: {path}")
    return path


def save_failure_artifacts(driver):
    try:
        log.error("failure at url: %s", driver.current_url)
        driver.save_screenshot("signup_failure.png")
        log.error("screenshot written to signup_failure.png")
    except WebDriverException as exc:
        log.error("could not capture failure artifacts: %s", exc)


def run(driver, wait):
    with step("open site"):
        driver.get(SITE_URL)
        time.sleep(3)

    with step("click Get Started"):
        find_first(wait, [(By.XPATH, "//button[normalize-space()='Get Started']")],
                   clickable=True, name="Get Started").click()
        time.sleep(2)

    with step("accept terms and conditions"):
        find_first(wait, [(By.ID, "remember")], clickable=True, name="terms checkbox").click()
        time.sleep(1)
        find_first(wait, [(By.XPATH, "//button[normalize-space()='Continue']")],
                   clickable=True, name="Continue").click()
        time.sleep(2)

    with step("fill personal details"):
        fill(wait, [(By.ID, "_r_0_-form-item")], "Test", "first name")
        fill(wait, [(By.ID, "_r_1_-form-item")], "User", "last name")
        fill(wait, [(By.ID, "_r_2_-form-item")], SIGNUP_EMAIL, "email")
        fill(wait, [(By.ID, "_r_4_-form-item")], "9822225555", "phone")
        fill(wait, [(By.XPATH, "//input[@name='password']")], "Test@1234", "password")
        fill(wait, [(By.XPATH, "//input[@name='confirmPassword']")], "Test@1234", "confirm password")
        time.sleep(1)

    with step("submit personal details"):
        find_first(wait, [(By.XPATH, "//button[normalize-space()='Next']")],
                   clickable=True, name="Next").click()
        time.sleep(5)

    with step("OTP verification"):
        log.info("OTP has been sent to your email: %s", SIGNUP_EMAIL)
        enter_otp(driver, wait, read_otp())
        time.sleep(2)

    with optional_step("click Verify"):
        click_js(driver, find_first(wait, [(By.XPATH, "//button[contains(.,'Verify')]")],
                                   clickable=True, name="Verify"))
        time.sleep(5)

    with step("advance past OTP step"):
        try:
            wait.until(EC.url_contains("step=details"))
        except WebDriverException:
            log.warning("url did not advance to step=details; clicking Next")
            click_js(driver, find_first(wait, [(By.XPATH, "//button[normalize-space()='Next']")],
                                        clickable=True, name="Next after OTP"))
            time.sleep(5)
            wait.until(EC.url_contains("step=details"))
        time.sleep(3)

    with step("fill agency details"):
        agency_name = find_first(wait, [(By.XPATH, "//input[@placeholder='Enter Agency Name']")],
                                 clickable=True, name="agency name")
        driver.execute_script("arguments[0].scrollIntoView();", agency_name)
        agency_name.click()
        agency_name.send_keys("Test Agency")
        fill(wait, [(By.XPATH, "//input[@placeholder='Enter Your Role in Agency']")], "Manager", "role")
        fill(wait, [(By.XPATH, "//input[@placeholder='Enter Your Agency Email Address']")],
             AGENCY_EMAIL, "agency email")
        fill(wait, [(By.XPATH, "//input[@placeholder='Enter Your Agency Website']")],
             "www.testagency.com", "agency website")
        fill(wait, [(By.XPATH, "//input[@placeholder='Enter Your Agency Address']")],
             "Kathmandu, Nepal", "agency address")
        time.sleep(1)
        select_first_option(driver, wait, "region dropdown")
        click_js(driver, find_first(wait, [(By.XPATH, "//button[normalize-space()='Next']")],
                                    clickable=True, name="Next"))
        time.sleep(3)

    with step("fill professional experience"):
        select_first_option(driver, wait, "experience dropdown")
        fill(wait, [
            (By.XPATH, "//input[@placeholder='Enter an approximate number.']"),
            (By.XPATH, "(//input[@type='number'])[1]"),
        ], "50", "students per year")
        fill(wait, [
            (By.XPATH, "//input[@placeholder='E.g., Undergraduate admissions to Canada.']"),
            (By.XPATH, "//input[@placeholder='E.g., Undergraduate admissions to Canada']"),
        ], "Undergraduate admissions to Canada", "focus area")
        fill(wait, [
            (By.XPATH, "//input[@placeholder='E.g., 90%']"),
            (By.XPATH, "//input[@placeholder='E.g., 90% ']"),
            (By.XPATH, "(//input[@type='number'])[2]"),
        ], "90", "success metrics")

    with step("select services offered"):
        for service in ("Career Counseling", "Admission Applications", "Visa Processing", "Test Prepration"):
            find_first(wait, [(By.XPATH, f"//label[normalize-space()='{service}']")],
                       clickable=True, name=f"service '{service}'").click()
            time.sleep(0.3)
        next_btn = find_first(wait, [(By.XPATH, "//button[normalize-space()='Next']")],
                              clickable=True, name="Next")
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
        click_js(driver, next_btn)
        time.sleep(3)

    with step("fill verification and preferences"):
        fill(wait, [
            (By.XPATH, "//input[@placeholder='Enter your registration number']"),
            (By.XPATH, "//input[@placeholder='Enter Your Registration Number']"),
        ], "REG-12345-TEST", "business registration number")
        time.sleep(1)

    with step("select destination country"):
        select_country(driver, wait)
        time.sleep(1)

    for label in ("Universit", "College"):
        with optional_step(f"select institution type '{label}'"):
            checkbox = find_first(wait, [
                (By.XPATH, f"//button[@role='checkbox' and (following-sibling::*[contains(text(),'{label}')]"
                           f" or preceding-sibling::*[contains(text(),'{label}')])]"),
                (By.XPATH, f"//label[contains(text(),'{label}')]//button"
                           f" | //button[contains(@aria-label,'{label}')]"),
            ], clickable=True, name=f"{label} checkbox")
            click_js(driver, checkbox)
            time.sleep(0.5)

    with step("fill certification"):
        fill(wait, [(By.XPATH, "//input[@placeholder='E.g., ICEF Certified Education Agent']")],
             "ICEF Certified Education Agent", "certification")
        time.sleep(1)

    with step("upload document"):
        upload_path = resolve_upload_file()
        find_first(wait, [(By.XPATH, "//input[@type='file']")], name="file input").send_keys(upload_path)
        time.sleep(2)

    with step("submit form"):
        click_js(driver, find_first(wait, [(By.XPATH, "//button[normalize-space()='Submit']")],
                                    clickable=True, name="Submit"))
        time.sleep(5)

    log.info("signup process completed; final url: %s", driver.current_url)


def select_country(driver, wait):
    """Pick a destination country from the multi-select, trying both UI variants."""
    try:
        dropdown = find_first(wait, [
            (By.XPATH, "//div[contains(@class,'flex flex-wrap items-center gap-1')]"),
        ], clickable=True, name="countries dropdown")
    except StepFailed as exc:
        log.warning("countries dropdown not found (%s); falling back to search input", exc)
        country_input = find_first(wait, [
            (By.XPATH, "//input[@placeholder='Search' or @placeholder='search'"
                       " or @placeholder='Select country']"),
        ], name="country search input")
        country_input.send_keys("Canada")
        time.sleep(1)
        find_first(wait, [(By.XPATH, "//*[@role='option']")], clickable=True, name="country option").click()
        return

    click_js(driver, dropdown)
    time.sleep(2)
    options = driver.find_elements(By.XPATH, "//*[@role='option']")
    if options:
        click_js(driver, options[0])
        return
    clicked = driver.execute_script("""
        var selectors = ['[data-radix-popper-content-wrapper]', '[role="listbox"]', '[data-state="open"]'];
        for (var i = 0; i < selectors.length; i++) {
            var el = document.querySelector(selectors[i]);
            if (el) {
                var items = el.querySelectorAll('[role="option"], li');
                if (items.length > 0) { items[0].click(); return true; }
            }
        }
        return false;
    """)
    if not clicked:
        raise StepFailed("countries dropdown opened but no options were available")


def main():
    try:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    except (WebDriverException, OSError) as exc:
        log.error("could not start Chrome: %s", exc)
        return 1
    try:
        driver.maximize_window()
        run(driver, WebDriverWait(driver, WAIT_TIMEOUT))
    except (StepFailed, WebDriverException) as exc:
        log.error("signup failed: %s", exc)
        save_failure_artifacts(driver)
        return 1
    except KeyboardInterrupt:
        log.error("interrupted by user")
        return 130
    finally:
        driver.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
