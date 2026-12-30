# pages/safari_page.py
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC

from logger import log
from pages.browser_page import BrowserPage


class SafariPage(BrowserPage):
    SEARCH_BOX = (AppiumBy.CSS_SELECTOR, 'input[name="word"]')
    SEARCH_BTN = (AppiumBy.CSS_SELECTOR, ".se-bn")

    def open_url(self, url):
        log.info(f"页面类：在 Safari 地址栏输入网址 {url}")
        # 1. 点击地址栏，确保键盘弹出
        self.safe.safe_click(AppiumBy.XPATH, "//XCUIElementTypeTextField")
        self.safe.safe_send_keys_to_active(url + "\n")

    def scroll_down(self, pixels=800):
        log.info(f"在 WebView 内向下滚动 {pixels}px")
        self.driver.execute_script(f"window.scrollBy(0, {pixels});")
        time.sleep(1)

    def switch_to_native(self):
        self.driver.switch_to.context("NATIVE_APP")
        log.info("✅ 已切回 NATIVE_APP")

    def click_back(self):
        log.info("点击 Safari 返回按钮")
        # 兼容英文/中文系统
        back_btn = self.wait.until(
            EC.element_to_be_clickable(
                (
                    AppiumBy.IOS_PREDICATE,
                    "type == 'XCUIElementTypeButton' AND (name == 'Back' OR label == 'Back' OR name == '返回' OR label == '返回')",
                )
            )
        )
        back_btn.click()
        time.sleep(2)
