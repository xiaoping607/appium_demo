# pages/chrome_page.py
import time
from appium.webdriver.common.appiumby import AppiumBy
from utils import SafeActions
from logger import log
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ChromePage:
    def __init__(self, driver):
        self.driver = driver
        self.safe = SafeActions(driver)
        self.wait = WebDriverWait(self.driver, 10)

    def open_url(self, url):
        log.info(f"页面类：在 Chrome 地址栏输入网址 {url}")
        
        # 获取地址栏元素
        address_bar = (AppiumBy.ID, 'com.android.chrome:id/url_bar')
        
        try:
            # 1. 显式等待，等地址栏出现
            element = self.wait.until(EC.element_to_be_clickable(address_bar))
            
            # 2. 原生控件，直接点击 + 传统输入，千万别用 JS
            element.click()
            element.send_keys(url)
            
            # 3. 按下回车
            self.driver.press_keycode(66)
            time.sleep(3)
            log.info("✅ 地址栏输入网址成功")
        except Exception as e:
            log.error(f"❌ 地址栏输入失败: {e}")
            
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
        time.sleep(5)
        # 百度的搜索框在网页里的 id 通常是 kw
        # 注意：进入 WebView 后，我们要用 CSS_SELECTOR 或者 XPath 来定位
        search_box = (AppiumBy.CSS_SELECTOR, '#index-kw') # 百度首页搜索框的CSS选择器
        # 如果你发现百度改版了，可以用更宽泛的定位：
        # search_box = (AppiumBy.XPATH, '//input[@type="search" or @id="kw"]')
        time.sleep(3)
        self.safe.safe_send_keys(*search_box, keyword)
        # 找百度搜索按钮并点击
        # search_btn = (AppiumBy.CSS_SELECTOR, '#index-bn') 
        # 如果找不到按钮，可以直接按回车
        # self.safe.safe_click(*search_btn)
        time.sleep(3) # 等搜索结果加载
        self.driver.press_keycode(66)