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
        self.driver.execute_script("mobile: changePermissions", 
                                   {"permissions": ["android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_COARSE_LOCATION"],
                                    "appPackage": "com.android.chrome",
                                    "action": "grant"
                                    })
        
        try:
            log.info(f"在 Chrome 打开网址: {url}")
            self.driver.get(url)
            time.sleep(3)
            log.info("✅ 地址栏输入网址成功")
        except Exception as e:
            log.error(f"❌ 地址栏输入失败: {e}")
            raise