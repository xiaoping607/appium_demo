import time
import pytest
from appium.webdriver.common.appiumby import AppiumBy
from logger import log
from pages.safari_page import SafariPage
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 注意：这里通过 parametrize 传参，让 conftest 知道要启动 iOS 环境
@pytest.mark.parametrize("driver", [{"platform": "iOS"}], indirect=True)
def test_ios_safari(driver):
    log.info("--- 开始测试 iOS Safari ---")
    log.info("打开safari浏览器")
    safari_page = SafariPage(driver)
    safari_page.open_url("wwww.baidu.com")

    log.info("切换到webview框架，方便进行网页内的元素定位")
    safari_page.switch_to_webview()

    log.info("在百度搜索页面输入关键字，点击搜索按钮")
    safari_page.search_in_baidu("appium")

    time.sleep(5)
    page_source = driver.page_source
    assert "Welcome" in page_source in page_source, "❌ 没有查询到appium！"
    log.info("✅ iOS Safari 测试通过！")

'''
# 注意：这里通过 parametrize 传参，让 conftest 知道要启动 iOS 环境
@pytest.mark.parametrize("driver", [{"platform": "iOS"}], indirect=True)
def test_ios_safari_2(driver):
    log.info("--- 开始测试 iOS Safari ---")
    log.info("打开safari浏览器")
    safari_page = SafariPage(driver)
    safari_page.open_url("wwww.baidu.com")

    log.info("切换到webview框架，方便进行网页内的元素定位")
    safari_page.switch_to_webview()

    log.info("在百度搜索页面输入关键字，点击搜索按钮")
    safari_page.search_in_baidu("appium")

    time.sleep(5)
    page_source = driver.page_source
    assert "Welcome" in page_source in page_source, "❌ 没有查询到appium！"
    log.info("✅ iOS Safari 测试通过！")
'''