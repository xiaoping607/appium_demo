# pages/safari_page.py
from appium.webdriver.common.appiumby import AppiumBy
from logger import log
from pages.browser_page import BrowserPage

class SafariPage(BrowserPage):
    SEARCH_BOX = (AppiumBy.CSS_SELECTOR, 'input[name="word"]')
    SEARCH_BTN = (AppiumBy.CSS_SELECTOR, '.se-bn')

    def open_url(self, url):
        log.info(f"页面类：在 Safari 地址栏输入网址 {url}")
        # 1. 点击地址栏，确保键盘弹出
        self.safe.safe_click(AppiumBy.XPATH, '//XCUIElementTypeTextField')
        self.safe.safe_send_keys_to_active (url + "\n")