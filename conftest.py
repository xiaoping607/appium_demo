import time
import pytest
import os
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from logger import log

def get_worker_index():
    worker = os.environ.get("PYTEST_XDIST_WORKER", "master")
    if worker == "master":
        return 0
    return int(worker.replace("gw", ""))

def get_sim_udid():
    idx = get_worker_index()
    udids = os.environ.get("SIM_UDIDS", "")
    if udids:
        arr = [u for u in udids.split(",") if u]
        if idx < len(arr):
            return arr[idx]
    # 本地回退映射
    mapping = {
        "gw0": "本地UDID_A",
        "gw1": "本地UDID_B",
        "master": "本地UDID_A",
    }
    return mapping.get(os.environ.get("PYTEST_XDIST_WORKER", "master"), "本地UDID_A")

def get_sim_name():
    matrix_dev = os.environ.get("MATRIX_DEVICE")
    if matrix_dev:
        return matrix_dev
    idx = get_worker_index()
    names = os.environ.get("SIM_NAMES", "")
    if names:
        arr = names.split(",")
        if idx < len(arr):
            return arr[idx]
    return os.environ.get("SIM_DEVICE_NAME", "iPhone 16 Pro")

def get_sim_version():
    idx = get_worker_index()
    versions = os.environ.get("SIM_VERSIONS", "")
    if versions:
        arr = versions.split(",")
        if idx < len(arr):
            return arr[idx]
    return os.environ.get("SIM_PLATFORM_VERSION", "18.3.1")

def get_appium_port():
    return 4723 + get_worker_index()

def get_wda_port():
    return 8100 + get_worker_index()

from utils import get_config, get_env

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
        options.device_name = get_sim_name() # 确保和你的模拟器名字一致
        options.platform_version = get_sim_version()        # 确保和你的模拟器版本一致
        options.set_capability('appium:noReset', True)
        options.udid = get_sim_udid() # 前一个值是获取当前环境的udid
        # 家用电脑上的模拟器udid:'E33E8975-D259-447B-AD47-CF3A7A6257C3'
        # 首次跑 iOS 时，最好给 WDA 一点启动时间
        worker = os.environ.get("PYTEST_XDIST_WORKER", "master")
        wda_port = 8100 + (int(worker.replace("gw", "")) if worker != "master" else 0)
        options.set_capability('appium:wdaLocalPort', wda_port)
        options.set_capability('appium:showXcodeLog', True)
        options.set_capability('appium:includeSafariInWebviews', True)
        options.set_capability('appium:derivedDataPath', f'/tmp/wda_derived_{worker}')

        from utils import get_config, get_env

        cfg = get_config()
        cfg["timeouts"]["webview"]
        cfg = get_config()

        options.bundle_id = cfg["ios"]["bundle_id"]
        options.automation_name = cfg["ios"]["automation_name"]
        options.set_capability('appium:wdaLaunchTimeout', cfg["timeouts"]["wda_launch"])
        options.set_capability('appium:simulatorStartupTimeout', cfg["timeouts"]["simulator_startup"])

    log.info(f"正在连接 Appium 服务端，目标设备: {options.device_name}...")
    port = get_appium_port()
    driver = None
    for attempt in range(2):
        try:
            driver = webdriver.Remote(f"http://127.0.0.1:{port}", options=options)
            break
        except Exception as e:
            if attempt == 1:
                raise
            log.warning(f"创建会话失败，重试: {e}")
            time.sleep(5)

    if driver is None:
        raise RuntimeError("未能创建 Appium 会话")
    time.sleep(2)

    yield driver
    
    log.info("--- 测试结束，关闭 Appium 会话 ---")
    if driver:
        driver.quit()

import os
import time
import pytest
from pytest_html import extras  # 需要 pytest-html >= 4.0

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.failed and report.when in ("setup", "call"):
        driver = item.funcargs.get("driver")
        ts = time.strftime("%Y%m%d_%H%M%S")
        name = item.name.replace("/", "_").replace("::", "_")

        if driver:
            os.makedirs("screenshots", exist_ok=True)
            path = f"screenshots/{name}_{ts}_failed.png"

            try:
                driver.save_screenshot(path)
                log.info(f"📸 失败截图已保存: {path}")

                # 关键：把图片作为 extra 加到 report
                if not hasattr(report, "extras"):
                    report.extras = []
                report.extras.append(extras.image(path, name="失败截图"))
            except Exception as e:
                log.error(f"失败截图保存失败: {e}")

            try:
                log.error(f"当前上下文: {driver.current_context}")
                log.error(f"所有上下文: {driver.contexts}")
            except Exception:
                pass
        else:
            log.error(f"测试失败但未拿到 driver（when={report.when}）")