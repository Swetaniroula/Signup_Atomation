"""Shared Selenium helpers for the signup automation scripts."""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

DEFAULT_TIMEOUT = 30

SELECT_FIRST_OPTION_SCRIPT = """
    var containers = document.querySelectorAll('[data-radix-popper-content-wrapper], [role="listbox"]');
    for (var i = 0; i < containers.length; i++) {
        var items = containers[i].querySelectorAll('[role="option"]');
        if (items.length > 0) { items[0].click(); return; }
    }
    var options = document.querySelectorAll('[role="option"]');
    if (options.length > 0) options[0].click();
"""

SELECT_FIRST_OPTION_FALLBACK_SCRIPT = """
    var selectors = ['[data-radix-popper-content-wrapper]', '[role="listbox"]', '[data-state="open"]'];
    for (var i = 0; i < selectors.length; i++) {
        var el = document.querySelector(selectors[i]);
        if (el) {
            var items = el.querySelectorAll('[role="option"], li');
            if (items.length > 0) { items[0].click(); return; }
        }
    }
"""


def start_driver(timeout=DEFAULT_TIMEOUT):
    """Launch a maximized Chrome session and return (driver, wait)."""
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    return driver, WebDriverWait(driver, timeout)


def js_click(driver, element):
    driver.execute_script("arguments[0].click();", element)


def scroll_into_view(driver, element, align_to_top=True):
    if align_to_top:
        driver.execute_script("arguments[0].scrollIntoView(true);", element)
    else:
        driver.execute_script("arguments[0].scrollIntoView();", element)


def click_when_clickable(driver, wait, xpath, use_js=False, pause=0):
    """Wait for an element to be clickable, click it and return it."""
    element = wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
    if use_js:
        js_click(driver, element)
    else:
        element.click()
    if pause:
        time.sleep(pause)
    return element


def find_first_present(wait, xpaths):
    """Return the first element matching any of the given xpaths.

    Raises the last timeout/exception when none of them are found.
    """
    last_error = None
    for xpath in xpaths:
        try:
            return wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        except Exception as error:  # noqa: BLE001 - try the next candidate locator
            last_error = error
    raise last_error


def fill_field(element, value, pause=0.5):
    """Click a field and type a value into it."""
    element.click()
    element.send_keys(value)
    if pause:
        time.sleep(pause)
    return element


def fill_first_present(wait, xpaths, value, pause=0.5):
    return fill_field(find_first_present(wait, xpaths), value, pause=pause)


def fill_by_xpath(driver, xpath, value, pause=0.5):
    return fill_field(driver.find_element(By.XPATH, xpath), value, pause=pause)


def fill_by_id(driver, element_id, value, pause=0.5):
    element = driver.find_element(By.ID, element_id)
    element.send_keys(value)
    if pause:
        time.sleep(pause)
    return element


def select_first_dropdown_option(driver, wait, dropdown_xpath="//button[@role='combobox']"):
    """Open a combobox dropdown and pick its first option."""
    dropdown = wait.until(EC.element_to_be_clickable((By.XPATH, dropdown_xpath)))
    scroll_into_view(driver, dropdown)
    time.sleep(1)
    js_click(driver, dropdown)
    time.sleep(2)
    driver.execute_script(SELECT_FIRST_OPTION_SCRIPT)
    time.sleep(2)


def click_label(driver, label_text, pause=0.3):
    element = driver.find_element(
        By.XPATH, "//label[normalize-space()='%s']" % label_text
    )
    element.click()
    if pause:
        time.sleep(pause)
    return element


def click_checkbox_near_text(driver, wait, text):
    """Click a Radix-style checkbox identified by nearby label text.

    Returns True when a checkbox was clicked, False when none was found.
    """
    xpaths = [
        "//button[@role='checkbox' and (following-sibling::*[contains(text(),'{0}')]"
        " or preceding-sibling::*[contains(text(),'{0}')])]".format(text),
        "//label[contains(text(),'{0}')]//button"
        " | //button[contains(@aria-label,'{0}')]".format(text),
    ]
    for xpath in xpaths:
        try:
            checkbox = wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        except Exception:  # noqa: BLE001 - try the next candidate locator
            continue
        js_click(driver, checkbox)
        return True
    return False


def enter_otp(driver, otp_code):
    """Type an OTP into either six single-digit boxes or one combined field."""
    otp_fields = driver.find_elements(By.XPATH, "//input[@maxlength='1']")
    if len(otp_fields) == 6:
        for field, digit in zip(otp_fields, otp_code):
            field.click()
            field.send_keys(digit)
            time.sleep(0.3)
        return

    try:
        otp_field = driver.find_element(By.XPATH, "//input[@maxlength='6']")
        otp_field.click()
        otp_field.clear()
        otp_field.send_keys(otp_code)
    except Exception:  # noqa: BLE001 - fall back to the first input on the page
        driver.find_element(By.XPATH, "//input").send_keys(otp_code)
