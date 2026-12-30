import base64
import glob
import os
import time

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from pytest_html import extras  # 需要 pytest-html >= 4.0

from logger import log
from utils import get_config, get_env


@pytest.fixture(scope="function")
def driver(request):
    # 从测试用例中获取平台名，默认是 Android
    platform = getattr(request, "param", {}).get("platform", "Android")
    app = getattr(request, "param", {}).get("app", "settings")
    cfg = get_config()
    env_name = get_env("APP_ENV", "local")

    if platform == "Android":
        log.info("--- 准备启动 Android 会话 ---")
        options = UiAutomator2Options()
        options.platform_name = "Android"
        # Android 设备名只读 config.yaml 的 android 段：environments.* 里的 device_name 是 iOS 的，
        # 之前用 cfg.get("device_name") 在 APP_ENV=local 时会把 Android 会话填成 iPhone 设备名
        options.device_name = cfg.get("android", {}).get("device_name", "emulator-5554")

        if app == "chrome":
            options.app_activity = "com.google.android.apps.chrome.Main"
            options.set_capability("browserName", "Chrome")
            options.set_capability(
                "appium:chromeOptions", {"args": ["--disable-fre", "--no-first-run"]}
            )
        else:
            options.app_package = "com.android.settings"
            options.app_activity = ".Settings"
        options.set_capability("appium:autoGrantPermissions", True)
        # 建议False时完成跑一次，调试时用True
        options.set_capability("appium:noReset", False)
        options.set_capability("appium:forceAppLaunch", True)
        options.set_capability("appium:autoGrantPermissions", True)
        options.set_capability("appium:uiautomator2ServerLaunchTimeout", 60000)
    else:
        log.info("--- 准备启动 iOS 会话 ---")
        options = XCUITestOptions()
        options.platform_name = "iOS"
        options.set_capability("appium:noReset", True)
        options.set_capability("appium:showXcodeLog", True)
        options.set_capability("appium:includeSafariInWebviews", True)

        options.device_name = get_env("MATRIX_DEVICE") or cfg.get("device_name", "iPhone 16 Pro")
        options.platform_version = cfg.get("platform_version", "18.3.1")
        options.bundle_id = cfg.get("bundle_id", "com.apple.mobilesafari")
        options.udid = get_env("SIM_UDIDS") or cfg.get(
            "udid", "E33E8975-D259-447B-AD47-CF3A7A6257C3"
        )

        options.automation_name = cfg["ios"]["automation_name"]
        options.set_capability("appium:wdaLaunchTimeout", cfg["timeouts"]["wda_launch"])
        options.set_capability(
            "appium:simulatorStartupTimeout", cfg["timeouts"]["simulator_startup"]
        )

        # 在真机上运行时，需特别配置
        if env_name == "real":
            if cfg.get("use_preinstalled_wda"):
                options.set_capability("appium:usePreinstalledWDA", True)
            else:
                options.set_capability("appium:useNewWDA", True)
                options.set_capability("appium:usePrebuiltWDA", False)

            if cfg.get("xcode_org_id"):
                options.set_capability("appium:xcodeOrgId", cfg["xcode_org_id"])
                options.set_capability("appium:xcodeSigningId", cfg["xcode_signing_id"])
                options.set_capability("appium:updatedWDABundleId", cfg["updated_wda_bundle_id"])

    log.info(f"正在连接 Appium 服务端，目标设备: {options.device_name}...")
    port = cfg["appium"]["base_port"]
    driver = None
    for attempt in range(2):
        try:
            driver = webdriver.Remote(f'{cfg["appium"]["base_url"]}:{port}', options=options)
            break
        except Exception as e:
            if attempt == 1:
                raise
            log.warning(f"创建会话失败，重试: {e}")
            time.sleep(5)

    if driver is None:
        raise RuntimeError("未能创建 Appium 会话")
    time.sleep(2)

    recording = False
    if env_name == "local":
        try:
            driver.start_recording_screen()
            recording = True
        except Exception as e:
            log.warning(f"开始录屏失败: {e}")

    yield driver

    if recording:
        try:
            data = driver.stop_recording_screen()
            if data:
                os.makedirs("videos", exist_ok=True)
                item_name = request.node.name.replace("/", "_").replace("::", "_")
                ts = time.strftime("%Y%m%d_%H%M%S")
                path = f"videos/{item_name}_{ts}.mp4"
                with open(path, "wb") as f:
                    f.write(base64.b64decode(data))
                log.info(f"🎥 录屏已保存: {path}")
        except Exception as e:
            log.warning(f"停止录屏失败: {e}")

    log.info("--- 测试结束，关闭 Appium 会话 ---")
    if driver:
        driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    def _tail(path, lines=50):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return "".join(f.readlines()[-lines:])
        except Exception:
            return ""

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
                html = (
                    f"<div>context: {driver.current_context}</div>"
                    f"<div>contexts: {driver.contexts}</div>"
                )
                report.extras.append(extras.html(html))
            except Exception as e:
                log.error(f"失败截图保存失败: {e}")

            try:
                log.error(f"当前上下文: {driver.current_context}")
                log.error(f"所有上下文: {driver.contexts}")
            except Exception:
                pass

        else:
            log.error(f"测试失败但未拿到 driver（when={report.when}）")

        # 打印 Appium 日志尾部
        for log_path in glob.glob("appium-*.log"):
            tail = _tail(log_path, 80)
            if tail:
                log.error(f"=== {log_path} 最后 80 行 ===\n{tail}")
