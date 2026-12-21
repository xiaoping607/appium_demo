# pages/base_page.py
import time
from appium.webdriver.common.appiumby import AppiumBy
from utils import SafeActions
from logger import log
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.safe = SafeActions(driver)
        self.wait = WebDriverWait(driver, 10)