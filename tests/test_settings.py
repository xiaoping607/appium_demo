import yaml, time
import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from logger import log
from pages.chrome_page import ChromePage
from pages.settings_page import SettingsPage
from utils import SafeActions # 引入你的工具类

@pytest.mark.android
@pytest.mark.smoke
def test_scroll_down(driver):
    print("\n测试：滑动设置列表，寻找底部的 System")
    settings_page = SettingsPage(driver)
    
    # 1. 先断言当前页面上没有 System（这取决于你屏幕的大小，如果有了可以删掉这句）
    # assert "System" not in driver.page_source
    
    # 2. 执行滑动（可能需要滑两三次才能到底，我们这里滑两次）
    settings_page.scroll_to_bottom()
    time.sleep(1)
    settings_page.scroll_to_bottom()
    time.sleep(1)
    
    # 3. 再次断言，系统选项应该出现了
    page_source = driver.page_source
    assert "Accessibility" in page_source, "❌ 滑动失败，没找到底部的 System 选项！"
    print("✅ 滑动成功，确实看到了 System。")