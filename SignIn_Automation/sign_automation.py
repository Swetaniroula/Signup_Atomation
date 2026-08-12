from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import time

from automation_utils import (
    click_checkbox_near_text,
    click_label,
    click_when_clickable,
    enter_otp,
    fill_by_id,
    fill_by_xpath,
    fill_first_present,
    js_click,
    scroll_into_view,
    select_first_dropdown_option,
    start_driver,
    SELECT_FIRST_OPTION_FALLBACK_SCRIPT,
)

# Setup
driver, wait = start_driver()

# Open the website
driver.get("https://authorized-partner.vercel.app/")
time.sleep(3)

# Click Get Started
click_when_clickable(driver, wait, "//button[normalize-space()='Get Started']", pause=2)

# Accept terms and conditions
checkbox = wait.until(EC.element_to_be_clickable((By.ID, "remember")))
checkbox.click()
time.sleep(1)

# Click Continue
click_when_clickable(driver, wait, "//button[normalize-space()='Continue']", pause=2)

# Fill in personal details
fill_first_present(wait, ["//*[@id='_r_0_-form-item']"], "Test")
fill_by_id(driver, "_r_1_-form-item", "User")
fill_by_id(driver, "_r_2_-form-item", "swetaniroula123+test101@gmail.com")
fill_by_id(driver, "_r_4_-form-item", "9822225555")
fill_by_xpath(driver, "//input[@name='password']", "Test@1234")
fill_by_xpath(driver, "//input[@name='confirmPassword']", "Test@1234", pause=1)

# Click Next to proceed
click_when_clickable(driver, wait, "//button[normalize-space()='Next']", pause=5)

# OTP verification
print("OTP has been sent to your email: swetaniroula123+test67@gmail.com")
otp_code = input("Enter the 6-digit OTP: ").strip()
time.sleep(2)

enter_otp(driver, otp_code)
time.sleep(2)

# Click verify if the button exists
try:
    click_when_clickable(driver, wait, "//button[contains(.,'Verify')]", use_js=True)
except Exception:
    pass

time.sleep(5)


try:
    wait.until(EC.url_contains("step=details"))
except Exception:
    try:
        click_when_clickable(
            driver, wait, "//button[normalize-space()='Next']", use_js=True, pause=5
        )
    except Exception:
        pass

time.sleep(3)

# Agency details
agency_name = wait.until(
    EC.element_to_be_clickable((By.XPATH, "//input[@placeholder='Enter Agency Name']"))
)
scroll_into_view(driver, agency_name, align_to_top=False)
agency_name.click()
agency_name.send_keys("Test Agency")
time.sleep(0.5)

fill_by_xpath(driver, "//input[@placeholder='Enter Your Role in Agency']", "Manager")
fill_by_xpath(
    driver,
    "//input[@placeholder='Enter Your Agency Email Address']",
    "swetaniroula123+test69@gmail.com",
)
fill_by_xpath(
    driver, "//input[@placeholder='Enter Your Agency Website']", "www.testagency.com"
)
fill_by_xpath(
    driver, "//input[@placeholder='Enter Your Agency Address']", "Kathmandu, Nepal", pause=1
)

select_first_dropdown_option(driver, wait)

click_when_clickable(
    driver, wait, "//button[normalize-space()='Next']", use_js=True, pause=3
)

# Professional experience
select_first_dropdown_option(driver, wait)

fill_first_present(
    wait,
    [
        "//input[@placeholder='Enter an approximate number.']",
        "(//input[@type='number'])[1]",
    ],
    "50",
)

fill_first_present(
    wait,
    [
        "//input[@placeholder='E.g., Undergraduate admissions to Canada.']",
        "//input[@placeholder='E.g., Undergraduate admissions to Canada']",
    ],
    "Undergraduate admissions to Canada",
)

# Success metrics
fill_first_present(
    wait,
    [
        "//input[@placeholder='E.g., 90%']",
        "//input[@placeholder='E.g., 90% ']",
        "(//input[@type='number'])[2]",
    ],
    "90",
)

# Select services offered
click_label(driver, "Career Counseling")
click_label(driver, "Admission Applications")
click_label(driver, "Visa Processing")
click_label(driver, "Test Prepration", pause=1)

next_btn3 = wait.until(
    EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Next']"))
)
scroll_into_view(driver, next_btn3)
js_click(driver, next_btn3)
time.sleep(3)

# Verification and preferences
fill_first_present(
    wait,
    [
        "//input[@placeholder='Enter your registration number']",
        "//input[@placeholder='Enter Your Registration Number']",
    ],
    "REG-12345-TEST",
    pause=1,
)

# Countries multi-select
try:
    click_when_clickable(
        driver,
        wait,
        "//div[contains(@class,'flex flex-wrap items-center gap-1')]",
        use_js=True,
        pause=2,
    )

    options = driver.find_elements(By.XPATH, "//*[@role='option']")
    if options:
        js_click(driver, options[0])
    else:
        driver.execute_script(SELECT_FIRST_OPTION_FALLBACK_SCRIPT)
except Exception:
    try:
        country_input = driver.find_element(
            By.XPATH,
            "//input[@placeholder='Search' or @placeholder='search' or @placeholder='Select country']",
        )
        country_input.send_keys("Canada")
        time.sleep(1)
        driver.find_element(By.XPATH, "//*[@role='option']").click()
    except Exception:
        pass

time.sleep(1)

# Select institution types
click_checkbox_near_text(driver, wait, "Universit")
time.sleep(0.5)
click_checkbox_near_text(driver, wait, "College")
time.sleep(0.5)

# Certification
fill_first_present(
    wait,
    ["//input[@placeholder='E.g., ICEF Certified Education Agent']"],
    "ICEF Certified Education Agent",
    pause=1,
)

# Upload document
file_input = driver.find_element(By.XPATH, "//input[@type='file']")
file_input.send_keys(r"C:\Users\sweta\Downloads\test_document.pdf")
time.sleep(2)

# Submit form
click_when_clickable(
    driver, wait, "//button[normalize-space()='Submit']", use_js=True, pause=5
)

print("Signup process completed.")
driver.quit()
