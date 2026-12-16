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
            
    def switch_to_webview(self):
        log.info("正在尝试切换到 WebView 时空...")
        # 有时候 WebView 需要一点时间才能准备好
        time.sleep(2) 
        contexts = self.driver.contexts
        log.info(f"当前 Contexts: {contexts}")
        
        for context in contexts:
            if "WEBVIEW" in context:
                self.driver.switch_to.context(context)
                log.info(f"成功切入网页时空: {context}")
                return True
        log.error("未找到 WebView 时空，可能网页还没加载出来")
        return False

    def search_in_baidu(self, keyword):
        log.info(f"在百度搜索框输入：{keyword}")
        # 百度的搜索框在网页里的 id 通常是 kw
        # 注意：进入 WebView 后，我们要用 CSS_SELECTOR 或者 XPath 来定位
        # 如果你发现百度改版了，可以用更宽泛的定位：
        # search_box = (AppiumBy.XPATH, '//input[@type="search" or @id="kw"]')
        self.safe.safe_send_keys(AppiumBy.CSS_SELECTOR, 'input[name="word"]', keyword)
        self.safe.safe_click(AppiumBy.CSS_SELECTOR, ".se-bn")