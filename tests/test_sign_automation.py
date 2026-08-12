import pytest
from selenium.webdriver.common.by import By

import sign_automation as sa
from conftest import FakeDriver, FakeElement, FakeWait

XP = By.XPATH


def make_driver(mapping=None, **kwargs):
    driver = FakeDriver(**kwargs)
    for locator, elements in (mapping or {}).items():
        by, xpath = locator
        driver.add(by, xpath, *elements)
    return driver


def personal_details_driver():
    return make_driver(
        {
            (By.ID, "_r_0_-form-item"): [FakeElement("first")],
            (By.ID, "_r_1_-form-item"): [FakeElement("last")],
            (By.ID, "_r_2_-form-item"): [FakeElement("email")],
            (By.ID, "_r_4_-form-item"): [FakeElement("phone")],
            (XP, "//input[@name='password']"): [FakeElement("password")],
            (XP, "//input[@name='confirmPassword']"): [FakeElement("confirm")],
            (XP, "//button[normalize-space()='Next']"): [FakeElement("next")],
        }
    )


class TestFindFirst:
    def test_returns_first_matching_xpath(self, driver, wait):
        second = FakeElement("second")
        driver.add(XP, "//b", second)

        assert sa.find_first(driver, wait, ["//a", "//b"]) is second

    def test_returns_none_when_nothing_matches(self, driver, wait):
        assert sa.find_first(driver, wait, ["//a", "//b"]) is None

    def test_clickable_condition_skips_disabled_elements(self, driver, wait):
        driver.add(XP, "//a", FakeElement("disabled", enabled=False))
        driver.add(XP, "//b", FakeElement("ok"))

        assert sa.find_first(driver, wait, ["//a", "//b"], clickable=True).name == "ok"

    def test_require_first_raises_when_missing(self, driver, wait):
        with pytest.raises(AssertionError):
            sa.require_first(driver, wait, ["//a"])

    def test_require_first_returns_element(self, driver, wait):
        element = FakeElement("found")
        driver.add(XP, "//a", element)

        assert sa.require_first(driver, wait, ["//a"]) is element


class TestOpenSiteAndTerms:
    def test_open_site_uses_default_url(self, driver):
        sa.open_site(driver)

        assert driver.visited == [sa.SITE_URL]

    def test_open_site_accepts_custom_url(self, driver):
        sa.open_site(driver, "https://staging.test/")

        assert driver.visited == ["https://staging.test/"]

    def test_accept_terms_clicks_all_three_controls(self):
        get_started = FakeElement("get_started")
        checkbox = FakeElement("checkbox")
        continue_btn = FakeElement("continue")
        driver = make_driver(
            {
                (XP, "//button[normalize-space()='Get Started']"): [get_started],
                (By.ID, "remember"): [checkbox],
                (XP, "//button[normalize-space()='Continue']"): [continue_btn],
            }
        )

        sa.accept_terms(driver, FakeWait(driver))

        assert (get_started.clicks, checkbox.clicks, continue_btn.clicks) == (1, 1, 1)

    def test_accept_terms_fails_without_checkbox(self):
        driver = make_driver(
            {(XP, "//button[normalize-space()='Get Started']"): [FakeElement("get_started")]}
        )

        with pytest.raises(Exception):
            sa.accept_terms(driver, FakeWait(driver))


class TestClickNext:
    def test_native_click_by_default(self):
        next_btn = FakeElement("next")
        driver = make_driver({(XP, "//button[normalize-space()='Next']"): [next_btn]})

        assert sa.click_next(driver, FakeWait(driver)) is next_btn
        assert next_btn.clicks == 1
        assert driver.scripts == []

    def test_js_click_and_scroll(self):
        next_btn = FakeElement("next")
        driver = make_driver({(XP, "//button[normalize-space()='Next']"): [next_btn]})

        sa.click_next(driver, FakeWait(driver), scroll=True, js_click=True)

        assert next_btn.clicks == 0
        assert driver.js_clicked() == [next_btn]
        assert any("scrollIntoView" in script for script in driver.script_sources())


class TestFillPersonalDetails:
    def test_fills_every_field_with_configured_data(self):
        driver = personal_details_driver()
        data = dict(sa.SIGNUP_DATA, first_name="Ada", last_name="L", email="a@b.c", phone="123", password="pw")

        sa.fill_personal_details(driver, FakeWait(driver), data)

        assert driver.find_element(By.ID, "_r_0_-form-item").keys == ["Ada"]
        assert driver.find_element(By.ID, "_r_1_-form-item").keys == ["L"]
        assert driver.find_element(By.ID, "_r_2_-form-item").keys == ["a@b.c"]
        assert driver.find_element(By.ID, "_r_4_-form-item").keys == ["123"]

    def test_password_and_confirmation_match(self):
        driver = personal_details_driver()

        sa.fill_personal_details(driver, FakeWait(driver), dict(sa.SIGNUP_DATA, password="Secret@1"))

        assert driver.find_element(XP, "//input[@name='password']").keys == ["Secret@1"]
        assert driver.find_element(XP, "//input[@name='confirmPassword']").keys == ["Secret@1"]

    def test_clicks_next_at_the_end(self):
        driver = personal_details_driver()

        sa.fill_personal_details(driver, FakeWait(driver))

        assert driver.find_element(XP, "//button[normalize-space()='Next']").clicks == 1


class TestOtp:
    def test_prompt_strips_whitespace(self, capsys):
        code = sa.prompt_for_otp("user@example.com", input_fn=lambda prompt: "  123456 \n")

        assert code == "123456"
        assert "user@example.com" in capsys.readouterr().out

    def test_enter_otp_distributes_digits_across_six_boxes(self):
        boxes = [FakeElement("box%d" % i, maxlength="1") for i in range(6)]
        driver = make_driver({(XP, "//input[@maxlength='1']"): boxes})

        sa.enter_otp(driver, "123456")

        assert [box.keys for box in boxes] == [["1"], ["2"], ["3"], ["4"], ["5"], ["6"]]
        assert all(box.clicks == 1 for box in boxes)

    def test_enter_otp_ignores_extra_digits_beyond_box_count(self):
        boxes = [FakeElement("box%d" % i, maxlength="1") for i in range(6)]
        driver = make_driver({(XP, "//input[@maxlength='1']"): boxes})

        sa.enter_otp(driver, "1234567")

        assert [box.keys for box in boxes] == [["1"], ["2"], ["3"], ["4"], ["5"], ["6"]]

    def test_enter_otp_falls_back_to_single_field(self):
        single = FakeElement("single", maxlength="6")
        driver = make_driver({(XP, "//input[@maxlength='6']"): [single]})

        sa.enter_otp(driver, "654321")

        assert single.keys == ["654321"]
        assert single.cleared == 1

    def test_enter_otp_falls_back_to_any_input(self):
        generic = FakeElement("generic")
        driver = make_driver({(XP, "//input"): [generic]})

        sa.enter_otp(driver, "111111")

        assert generic.keys == ["111111"]

    def test_click_verify_uses_js_click(self):
        verify = FakeElement("verify")
        driver = make_driver({(XP, "//button[contains(.,'Verify')]"): [verify]})

        assert sa.click_verify(driver, FakeWait(driver)) is True
        assert driver.js_clicked() == [verify]

    def test_click_verify_is_optional(self, driver, wait):
        assert sa.click_verify(driver, wait) is False
        assert driver.scripts == []

    def test_advance_after_otp_short_circuits_on_url(self, wait):
        driver = wait.driver
        driver.current_url = "https://example.test/signup?step=details"

        assert sa.advance_after_otp(driver, wait) is True
        assert driver.scripts == []

    def test_advance_after_otp_clicks_next_when_url_unchanged(self):
        next_btn = FakeElement("next")
        driver = make_driver({(XP, "//button[normalize-space()='Next']"): [next_btn]})

        assert sa.advance_after_otp(driver, FakeWait(driver)) is True
        assert driver.js_clicked() == [next_btn]

    def test_advance_after_otp_returns_false_when_stuck(self, driver, wait):
        assert sa.advance_after_otp(driver, wait) is False


class TestDropdowns:
    def test_select_first_dropdown_option_runs_option_script(self):
        combobox = FakeElement("combobox")
        driver = make_driver({(XP, "//button[@role='combobox']"): [combobox]})

        sa.select_first_dropdown_option(driver, FakeWait(driver))

        assert driver.js_clicked() == [combobox]
        assert sa.SELECT_FIRST_OPTION_SCRIPT in driver.script_sources()

    def test_select_first_dropdown_option_requires_combobox(self, driver, wait):
        with pytest.raises(Exception):
            sa.select_first_dropdown_option(driver, wait)

    def test_select_first_country_clicks_first_option(self):
        dropdown = FakeElement("countries")
        option = FakeElement("Canada")
        driver = make_driver(
            {
                (XP, "//div[contains(@class,'flex flex-wrap items-center gap-1')]"): [dropdown],
                (XP, "//*[@role='option']"): [option],
            }
        )

        assert sa.select_first_country(driver, FakeWait(driver)) is True
        assert driver.js_clicked() == [dropdown, option]

    def test_select_first_country_falls_back_to_script(self):
        dropdown = FakeElement("countries")
        driver = make_driver(
            {(XP, "//div[contains(@class,'flex flex-wrap items-center gap-1')]"): [dropdown]}
        )

        sa.select_first_country(driver, FakeWait(driver))

        assert sa.SELECT_FIRST_COUNTRY_SCRIPT in driver.script_sources()

    def test_select_first_country_falls_back_to_search(self):
        search = FakeElement("search")
        option = FakeElement("Canada")
        driver = make_driver(
            {
                (
                    XP,
                    "//input[@placeholder='Search' or @placeholder='search' or @placeholder='Select country']",
                ): [search],
                (XP, "//*[@role='option']"): [option],
            }
        )

        assert sa.select_first_country(driver, FakeWait(driver)) is True
        assert search.keys == ["Canada"]
        assert option.clicks == 1

    def test_search_country_returns_false_when_absent(self, driver):
        assert sa.search_country(driver) is False


class TestInstitutionTypes:
    def test_selects_sibling_checkbox(self):
        checkbox = FakeElement("universities")
        xpath = (
            "//button[@role='checkbox' and (following-sibling::*[contains(text(),'Universit')] "
            "or preceding-sibling::*[contains(text(),'Universit')])]"
        )
        driver = make_driver({(XP, xpath): [checkbox]})

        assert sa.select_institution_type(driver, FakeWait(driver), "Universit") is True
        assert driver.js_clicked() == [checkbox]

    def test_selects_label_fallback(self):
        checkbox = FakeElement("colleges")
        xpath = "//label[contains(text(),'College')]//button | //button[contains(@aria-label,'College')]"
        driver = make_driver({(XP, xpath): [checkbox]})

        assert sa.select_institution_type(driver, FakeWait(driver), "College") is True

    def test_returns_false_when_no_checkbox(self, driver, wait):
        assert sa.select_institution_type(driver, wait, "Universit") is False
        assert driver.scripts == []


class TestServicesAndUpload:
    def test_select_services_clicks_each_label(self):
        labels = {
            service: FakeElement(service) for service in sa.SERVICES
        }
        driver = make_driver(
            {
                (XP, "//label[normalize-space()='%s']" % service): [element]
                for service, element in labels.items()
            }
        )

        sa.select_services(driver)

        assert all(element.clicks == 1 for element in labels.values())

    def test_select_services_accepts_custom_list(self):
        element = FakeElement("Only")
        driver = make_driver({(XP, "//label[normalize-space()='Only']"): [element]})

        sa.select_services(driver, ["Only"])

        assert element.clicks == 1

    def test_upload_document_sends_path_to_file_input(self):
        file_input = FakeElement("file")
        driver = make_driver({(XP, "//input[@type='file']"): [file_input]})

        sa.upload_document(driver, "/tmp/doc.pdf")

        assert file_input.keys == ["/tmp/doc.pdf"]

    def test_submit_form_uses_js_click(self):
        submit = FakeElement("submit")
        driver = make_driver({(XP, "//button[normalize-space()='Submit']"): [submit]})

        sa.submit_form(driver, FakeWait(driver))

        assert driver.js_clicked() == [submit]


class TestAgencyAndExperienceSteps:
    def agency_driver(self):
        return make_driver(
            {
                (XP, "//input[@placeholder='Enter Agency Name']"): [FakeElement("name")],
                (XP, "//input[@placeholder='Enter Your Role in Agency']"): [FakeElement("role")],
                (XP, "//input[@placeholder='Enter Your Agency Email Address']"): [FakeElement("email")],
                (XP, "//input[@placeholder='Enter Your Agency Website']"): [FakeElement("website")],
                (XP, "//input[@placeholder='Enter Your Agency Address']"): [FakeElement("address")],
                (XP, "//button[@role='combobox']"): [FakeElement("combobox")],
                (XP, "//button[normalize-space()='Next']"): [FakeElement("next")],
            }
        )

    def test_fill_agency_details_populates_fields_and_advances(self):
        driver = self.agency_driver()

        sa.fill_agency_details(driver, FakeWait(driver))

        assert driver.find_element(XP, "//input[@placeholder='Enter Agency Name']").keys == [
            sa.SIGNUP_DATA["agency_name"]
        ]
        assert driver.find_element(XP, "//input[@placeholder='Enter Your Agency Address']").keys == [
            sa.SIGNUP_DATA["agency_address"]
        ]
        assert driver.find_element(XP, "//button[normalize-space()='Next']") in driver.js_clicked()

    def test_fill_professional_experience_uses_placeholder_fields(self):
        elements = {
            (XP, "//button[@role='combobox']"): [FakeElement("combobox")],
            (XP, "//input[@placeholder='Enter an approximate number.']"): [FakeElement("students")],
            (XP, "//input[@placeholder='E.g., Undergraduate admissions to Canada.']"): [FakeElement("focus")],
            (XP, "//input[@placeholder='E.g., 90%']"): [FakeElement("metrics")],
            (XP, "//button[normalize-space()='Next']"): [FakeElement("next")],
        }
        elements.update(
            {
                (XP, "//label[normalize-space()='%s']" % service): [FakeElement(service)]
                for service in sa.SERVICES
            }
        )
        driver = make_driver(elements)

        sa.fill_professional_experience(driver, FakeWait(driver))

        assert driver.find_element(XP, "//input[@placeholder='Enter an approximate number.']").keys == [
            sa.SIGNUP_DATA["students_per_year"]
        ]
        assert driver.find_element(XP, "//input[@placeholder='E.g., 90%']").keys == [
            sa.SIGNUP_DATA["success_metric"]
        ]

    def test_fill_professional_experience_uses_numeric_fallbacks(self):
        elements = {
            (XP, "//button[@role='combobox']"): [FakeElement("combobox")],
            (XP, "(//input[@type='number'])[1]"): [FakeElement("students")],
            (XP, "//input[@placeholder='E.g., Undergraduate admissions to Canada']"): [FakeElement("focus")],
            (XP, "(//input[@type='number'])[2]"): [FakeElement("metrics")],
            (XP, "//button[normalize-space()='Next']"): [FakeElement("next")],
        }
        elements.update(
            {
                (XP, "//label[normalize-space()='%s']" % service): [FakeElement(service)]
                for service in sa.SERVICES
            }
        )
        driver = make_driver(elements)

        sa.fill_professional_experience(driver, FakeWait(driver))

        assert driver.find_element(XP, "(//input[@type='number'])[1]").keys == [
            sa.SIGNUP_DATA["students_per_year"]
        ]
        assert driver.find_element(XP, "(//input[@type='number'])[2]").keys == [
            sa.SIGNUP_DATA["success_metric"]
        ]

    def test_fill_verification_preferences_completes_step(self):
        driver = make_driver(
            {
                (XP, "//input[@placeholder='Enter Your Registration Number']"): [FakeElement("reg")],
                (XP, "//input[@placeholder='E.g., ICEF Certified Education Agent']"): [FakeElement("cert")],
                (XP, "//input[@type='file']"): [FakeElement("file")],
            }
        )

        sa.fill_verification_preferences(driver, FakeWait(driver), dict(sa.SIGNUP_DATA, document_path="/tmp/d.pdf"))

        assert driver.find_element(XP, "//input[@placeholder='Enter Your Registration Number']").keys == [
            sa.SIGNUP_DATA["registration_number"]
        ]
        assert driver.find_element(XP, "//input[@type='file']").keys == ["/tmp/d.pdf"]

    def test_fill_verification_preferences_requires_registration_field(self):
        driver = make_driver({(XP, "//input[@type='file']"): [FakeElement("file")]})

        with pytest.raises(AssertionError):
            sa.fill_verification_preferences(driver, FakeWait(driver))


class TestRunSignupAndMain:
    def test_run_signup_executes_every_step_in_order(self, monkeypatch, capsys):
        calls = []

        def record(name, result=None):
            def stub(*args, **kwargs):
                calls.append(name)
                return result

            return stub

        for name in [
            "open_site",
            "accept_terms",
            "fill_personal_details",
            "enter_otp",
            "click_verify",
            "advance_after_otp",
            "fill_agency_details",
            "fill_professional_experience",
            "fill_verification_preferences",
            "submit_form",
        ]:
            monkeypatch.setattr(sa, name, record(name))
        monkeypatch.setattr(sa, "prompt_for_otp", record("prompt_for_otp", "123456"))

        sa.run_signup(FakeDriver(), object())

        assert calls == [
            "open_site",
            "accept_terms",
            "fill_personal_details",
            "prompt_for_otp",
            "enter_otp",
            "click_verify",
            "advance_after_otp",
            "fill_agency_details",
            "fill_professional_experience",
            "fill_verification_preferences",
            "submit_form",
        ]
        assert "Signup process completed." in capsys.readouterr().out

    def test_main_quits_driver_even_when_signup_fails(self, monkeypatch):
        driver = FakeDriver()
        monkeypatch.setattr(sa, "create_driver", lambda: driver)
        monkeypatch.setattr(sa, "WebDriverWait", lambda drv, timeout: FakeWait(drv))

        def boom(*args, **kwargs):
            raise RuntimeError("signup failed")

        monkeypatch.setattr(sa, "run_signup", boom)

        with pytest.raises(RuntimeError):
            sa.main()

        assert driver.quits == 1

    def test_main_runs_signup_with_configured_timeout(self, monkeypatch):
        driver = FakeDriver()
        timeouts = []
        monkeypatch.setattr(sa, "create_driver", lambda: driver)
        monkeypatch.setattr(
            sa, "WebDriverWait", lambda drv, timeout: timeouts.append(timeout) or FakeWait(drv)
        )
        monkeypatch.setattr(sa, "run_signup", lambda *args, **kwargs: None)

        sa.main()

        assert timeouts == [sa.WAIT_TIMEOUT]
        assert driver.quits == 1

    def test_create_driver_maximizes_window(self, monkeypatch):
        driver = FakeDriver()
        monkeypatch.setattr(sa, "ChromeDriverManager", lambda: type("M", (), {"install": lambda self: "/chromedriver"})())
        monkeypatch.setattr(sa, "Service", lambda path: ("service", path))
        monkeypatch.setattr(sa.webdriver, "Chrome", lambda service: driver)

        assert sa.create_driver() is driver
        assert driver.maximized == 1
