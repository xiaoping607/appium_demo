# pages/chrome_page.py
import time
from appium.webdriver.common.appiumby import AppiumBy
from logger import log
from selenium.webdriver.support import expected_conditions as EC
from pages.browser_page import BrowserPage

class ChromePage(BrowserPage):
    SEARCH_BOX = (AppiumBy.CSS_SELECTOR, 'input[name="word"]')
    SEARCH_BTN = (AppiumBy.CSS_SELECTOR, '.se-bn')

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
            raise