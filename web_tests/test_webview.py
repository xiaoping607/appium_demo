import yaml, time
import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from logger import log
from pages.chrome_page import ChromePage
from pages.settings_page import SettingsPage
from utils import SafeActions # 引入你的工具类

def test_baidu_search(driver):
    log.info("\n--- 开始测试：Chrome 直接打开百度搜索页 ---")
    chrome = ChromePage(driver)
    
    driver.activate_app('com.android.chrome')
    
    # 【降维打击】：拼接带参数的搜索 URL
    keyword = "Appium"
    search_url = f"https://www.baidu.com/s?wd={keyword}"
    
    # 直接把搜索页面的 URL 输入进去
    chrome.open_url(search_url)
    
    # 切入 WebView
    if chrome.switch_to_webview():
        time.sleep(3) # 等待网页加载出搜索结果
        
        # 断言：看看当前页面的源码里有没有 Appium
        page_source = driver.page_source
        assert keyword in page_source, f"❌ 百度搜索失败，没找到 {keyword} 结果！"
        log.info("✅ 断言成功，百度搜索成功！")