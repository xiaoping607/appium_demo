import time
import pytest
import os
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from logger import log

def get_sim_udid():
    # xdist worker 环境变量 PYTEST_XDIST_WORKER = gw0, gw1...
    worker = os.environ.get("PYTEST_XDIST_WORKER", "master")
    mapping = {
        "gw0": "E33E8975-D259-447B-AD47-CF3A7A6257C3",
        "gw1": "6CE02061-32CF-44BA-BE0F-03D2D95BF5AC",
        "master": "6CE02061-32CF-44BA-BE0F-03D2D95BF5AC",
    }
    return mapping.get(worker, "UDID_A")

@pytest.fixture(scope="function")
def driver(request):
    # 从测试用例中获取平台名，默认是 Android
    platform = getattr(request, "param", {}).get("platform", "Android")
    
    if platform == "Android":
        log.info("--- 准备启动 Android 会话 ---")
        options = UiAutomator2Options()
        options.platform_name = 'Android'
        options.device_name = 'emulator-5554'
        options.app_package = 'com.android.settings'
        options.app_activity = '.Settings'
        options.set_capability('appium:noReset', True)
        options.set_capability('appium:forceAppLaunch', True)
        options.set_capability('appium:autoGrantPermissions', True)
        options.set_capability('appium:uiautomator2ServerLaunchTimeout', 60000)
    else:
        log.info("--- 准备启动 iOS 会话 ---")
        options = XCUITestOptions()
        options.platform_name = 'iOS'
        options.device_name = 'iPhone 17 Pro' # 确保和你的模拟器名字一致
        options.platform_version = '26.2'         # 确保和你的模拟器版本一致
        options.bundle_id = 'com.apple.mobilesafari' # 测试 Safari 浏览器
        options.automation_name = 'XCUITest'
        options.set_capability('appium:noReset', True)
        options.udid = os.environ.get("SIM_UDID") or get_sim_udid() # 前一个值是获取当前环境的udid
        # 家用电脑上的模拟器udid:'E33E8975-D259-447B-AD47-CF3A7A6257C3'
        # 首次跑 iOS 时，最好给 WDA 一点启动时间
        options.set_capability('appium:wdaLaunchTimeout', 240000) 
        options.set_capability('appium:showXcodeLog', True)
        options.set_capability('appium:includeSafariInWebviews', True)

    worker = os.environ.get("PYTEST_XDIST_WORKER", "master")
    log.info(f"正在连接 Appium 服务端，目标设备: {options.device_name}...")
    port = 4723 + int(worker.replace("gw", "")) if worker != "master" else 4723
    driver = webdriver.Remote(f"http://127.0.0.1:{port}", options=options)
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