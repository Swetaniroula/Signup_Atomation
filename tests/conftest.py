import os
import sys

import pytest
from selenium.common.exceptions import NoSuchElementException, TimeoutException

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "SignIn_Automation"))

import sign_automation  # noqa: E402


class FakeElement:
    """Minimal stand-in for a Selenium WebElement that records interactions."""

    def __init__(self, name="element", displayed=True, enabled=True, maxlength=None):
        self.name = name
        self.displayed = displayed
        self.enabled = enabled
        self.maxlength = maxlength
        self.clicks = 0
        self.cleared = 0
        self.keys = []

    def click(self):
        self.clicks += 1

    def clear(self):
        self.cleared += 1

    def send_keys(self, value):
        self.keys.append(value)

    def is_displayed(self):
        return self.displayed

    def is_enabled(self):
        return self.enabled

    def get_attribute(self, name):
        if name == "maxlength":
            return self.maxlength
        return None

    @property
    def text(self):
        return self.name

    def __repr__(self):
        return "FakeElement(%r)" % self.name


class FakeDriver:
    """Fake WebDriver backed by a {(by, locator): [elements]} mapping."""

    def __init__(self, elements=None, current_url="https://example.test/"):
        self.elements = dict(elements or {})
        self.current_url = current_url
        self.visited = []
        self.scripts = []
        self.maximized = 0
        self.quits = 0

    def add(self, by, locator, *elements):
        self.elements.setdefault((by, locator), []).extend(elements)

    def get(self, url):
        self.visited.append(url)

    def maximize_window(self):
        self.maximized += 1

    def quit(self):
        self.quits += 1

    def find_elements(self, by, locator):
        return list(self.elements.get((by, locator), []))

    def find_element(self, by, locator):
        found = self.find_elements(by, locator)
        if not found:
            raise NoSuchElementException("no element for %s=%s" % (by, locator))
        return found[0]

    def execute_script(self, script, *args):
        self.scripts.append((script, args))

    def script_sources(self):
        return [script for script, _ in self.scripts]

    def js_clicked(self):
        """Elements that were clicked via execute_script('arguments[0].click();')."""
        return [args[0] for script, args in self.scripts if "click()" in script and args]


class FakeWait:
    """Evaluates real expected_conditions against a FakeDriver, once."""

    def __init__(self, driver):
        self.driver = driver
        self.calls = 0

    def until(self, condition):
        self.calls += 1
        try:
            result = condition(self.driver)
        except NoSuchElementException:
            result = False
        if not result:
            raise TimeoutException("condition not met: %r" % condition)
        return result


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    """Keep unit tests fast: waits are behaviourally irrelevant."""
    monkeypatch.setattr(sign_automation, "pause", lambda seconds: None)


@pytest.fixture
def driver():
    return FakeDriver()


@pytest.fixture
def wait(driver):
    return FakeWait(driver)
