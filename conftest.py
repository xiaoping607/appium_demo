import time
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from logger import log

@pytest.fixture(scope="function")
def driver():
    log.info("--- 准备启动 Appium 会话 ---")
    options = UiAutomator2Options()
    options.platform_name = 'Android'
    options.device_name = 'emulator-5554'
    options.app_package = 'com.android.settings'
    options.app_activity = '.Settings'
    options.set_capability('appium:noReset', True)
    options.set_capability('appium:forceAppLaunch', True)
    options.set_capability('appium:autoGrantPermissions', True)
    options.set_capability('appium:uiautomator2ServerLaunchTimeout', 60000)

    driver = webdriver.Remote('http://127.0.0.1:4723', options=options)
    time.sleep(2)
    
    yield driver
    
    log.info("--- 测试结束，关闭 Appium 会话 ---")
    driver.quit()

# 失败自动截图钩子（保留）
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")
        if driver:
            import os
            if not os.path.exists("screenshots"):
                os.makedirs("screenshots")
            screenshot_name = f"screenshots/{item.name}_failed.png"
            driver.save_screenshot(screenshot_name)
            log.error(f"📸 测试失败，截图已保存至: {screenshot_name}")