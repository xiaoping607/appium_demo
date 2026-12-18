# pages/chrome_page.py
import time
from appium.webdriver.common.appiumby import AppiumBy
from utils import SafeActions
from logger import log
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class SafariPage:
    def __init__(self, driver):
        self.driver = driver
        self.safe = SafeActions(driver)
        self.wait = WebDriverWait(self.driver, 10)

    def open_url(self, url):
        log.info(f"页面类：在 Chrome 地址栏输入网址 {url}")
        
        # 1. 点击地址栏，确保键盘弹出
        self.safe.safe_click(AppiumBy.XPATH, '//XCUIElementTypeTextField')
    
        self.safe.safe_send_keys_to_active (url + "\n")
            
    def switch_to_webview(self, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            contexts = self.driver.contexts
            webview = next((c for c in contexts if "WEBVIEW" in c.upper()), None)
            if webview:
                try:
                    self.driver.switch_to.context(webview)
                    log.info(f"✅ 已切换到 {webview}")
                    return True
                except Exception as e:
                    log.error(f"❌ 切换到 {webview} 失败: {e}")
                    # 不立刻返回，继续重试
            time.sleep(1)

        msg = f"❌ 未找到 WebView，当前 contexts: {self.driver.contexts}"
        log.error(msg)
        raise AssertionError(msg)

    def search_in_baidu(self, keyword):
        log.info(f"在百度搜索框输入：{keyword}")
        # 百度的搜索框在网页里的 id 通常是 kw
        # 注意：进入 WebView 后，我们要用 CSS_SELECTOR 或者 XPath 来定位
        # 如果你发现百度改版了，可以用更宽泛的定位：
        # search_box = (AppiumBy.XPATH, '//input[@type="search" or @id="kw"]')
        self.safe.safe_send_keys(AppiumBy.CSS_SELECTOR, 'input[name="word"]', keyword)
        self.safe.safe_click(AppiumBy.CSS_SELECTOR, ".se-bn")

    def wait_search_result(self, expected_text="Welcome", timeout=20):
        """
        等待搜索结果页出现指定关键字，返回 page_source。
        找不到则抛 TimeoutException。
        """
        log.info(f"等待搜索结果出现关键字: {expected_text}")

        def _source_contains(driver):
            source = driver.page_source or ""
            return expected_text in source

        self.wait = WebDriverWait(self.driver, timeout)
        result = self.wait.until(_source_contains)
        log.info("✅ 搜索结果已出现")
        return result