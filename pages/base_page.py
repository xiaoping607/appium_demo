# pages/base_page.py
from selenium.webdriver.support.ui import WebDriverWait

from utils import SafeActions, get_config


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.safe = SafeActions(driver)
        self.wait = WebDriverWait(driver, 10)
        self.configs = get_config()
