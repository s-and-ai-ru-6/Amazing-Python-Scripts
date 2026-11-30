"""Offline demonstration of FacebookLogin's public login flow."""
import builtins
import runpy
import sys
import types
from unittest.mock import patch


SCRIPT_PATH = "Automate Facebook bot/script.py"


class FakeElement:
    def __init__(self, driver, element_id):
        self.driver = driver
        self.element_id = element_id

    def send_keys(self, value):
        label = "email" if self.element_id == "email" else "password"
        self.driver.events.append(f"{label}:{value}")

    def click(self):
        self.driver.events.append(f"click:{self.element_id}")


class FakeDriver:
    def __init__(self):
        self.events = []
        self.switch_to = types.SimpleNamespace(active_element=FakeElement(self, "active"))

    def get(self, url):
        self.events.append(f"navigate:{url}")

    def find_element_by_id(self, element_id):
        return FakeElement(self, element_id)

    def find_element_by_class_name(self, class_name):
        return FakeElement(self, class_name)


def _load_login_class(driver):
    selenium = types.ModuleType("selenium")
    selenium.webdriver = types.SimpleNamespace(Chrome=lambda **_kwargs: driver)
    webdriver_manager = types.ModuleType("webdriver_manager")
    chrome = types.ModuleType("webdriver_manager.chrome")
    chrome.ChromeDriverManager = type(
        "ChromeDriverManager", (), {"install": lambda self: "fake-driver"}
    )
    replacements = {
        "pyautogui": types.ModuleType("pyautogui"),
        "selenium": selenium,
        "webdriver_manager": webdriver_manager,
        "webdriver_manager.chrome": chrome,
    }
    # The legacy module reads the group list and message before defining the
    # class. Both prompts are fixture-only; its normal CLI entry point is skipped.
    with patch.dict(sys.modules, replacements), \
            patch.object(builtins, "input", side_effect=["", ""]), \
            patch("time.sleep"):
        namespace = runpy.run_path(SCRIPT_PATH, run_name="offline_example")
    module_globals = namespace["FacebookLogin"].__init__.__globals__
    module_globals["groupid"] = []
    module_globals["time"].sleep = lambda _seconds: None
    module_globals["sleep"] = lambda _seconds: None
    return namespace["FacebookLogin"]


def demonstrate_login(email, password):
    """Return the fake driver's trace; never opens a browser or sends a request."""
    driver = FakeDriver()
    login_class = _load_login_class(driver)
    bot = login_class(email=email, password=password, browser="Chrome")
    bot.login()
    return driver.events
