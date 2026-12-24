# utils.py
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from logger import log
import time
import functools
import os
import yaml


# 定义我们常见的弹窗列表（提前写死，全局通用）
COMMON_POPUPS = [
    # Android 权限弹窗
    (AppiumBy.ID, 'com.android.permissioncontroller:id/permission_allow_button'),
    (AppiumBy.ID, 'com.android.permissioncontroller:id/permission_deny_button'),
    (AppiumBy.XPATH, '//android.widget.Button[@resource-id="android:id/button2"]'),

    # iOS 系统/原生弹窗（英文/中文）
    (AppiumBy.IOS_PREDICATE, "type == 'XCUIElementTypeButton' AND (name == '关闭' OR label == '关闭')"),
    (AppiumBy.IOS_PREDICATE, "type == 'XCUIElementTypeButton' AND (name == 'OK' OR label == 'OK')"),
    (AppiumBy.IOS_PREDICATE, "type == 'XCUIElementTypeAlert'"),

    # WebView 内百度常见弹窗关闭按钮（CSS）
    (AppiumBy.CSS_SELECTOR, '.dialog-close'),
    (AppiumBy.CSS_SELECTOR, '.close'),
    (AppiumBy.CSS_SELECTOR, '[class*=close]'),
    (AppiumBy.XPATH, '//*[contains(text(), "关闭")]'),
    (AppiumBy.XPATH, '//*[contains(text(), "以后再说")]'),
]
class SafeActions:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 10)

    def close_popups(self, max_rounds=3):
        """关闭当前页面上的常见弹窗，最多尝试 max_rounds 轮"""
        driver = self.driver
        for _ in range(max_rounds):
            context = getattr(driver, "current_context", "NATIVE_APP")
            platform = getattr(driver, "capabilities", {}).get("platformName", "")
            closed = False

            if context == "NATIVE_APP":
                try:
                    alert = driver.switch_to.alert
                    log.info(f"发现原生弹窗: {alert.text}")
                    alert.accept()
                    time.sleep(1)
                    closed = True
                except Exception:
                    pass

            for locator_type, locator_value in COMMON_POPUPS:
                if context == "NATIVE_APP":
                    if platform == "iOS" and locator_type == AppiumBy.ID:
                        continue
                    if platform == "Android" and locator_type == AppiumBy.IOS_PREDICATE:
                        continue
                    if locator_type in (AppiumBy.CSS_SELECTOR, AppiumBy.XPATH):
                        continue
                else:
                    if locator_type in (AppiumBy.ID, AppiumBy.IOS_PREDICATE):
                        continue

                try:
                    element = WebDriverWait(driver, 1).until(
                        EC.element_to_be_clickable((locator_type, locator_value))
                    )
                    element.click()
                    log.info(f"拦截并关闭了突发弹窗: {locator_value}")
                    time.sleep(1)
                    closed = True
                    break
                except Exception:
                    continue

            if not closed:
                break

    # @catch_popups 由于点击弹框会误点击元素导致当前高亮元素失效，这里不加装饰器
    def safe_send_keys_to_active(self, text, timeout=10):
        log.info(f"尝试向当前焦点元素输入文本: {text}")
        end = time.time() + timeout
        while time.time() < end:
            try:
                active = self.driver.switch_to.active_element
                if active is not None:
                    active.send_keys(text)
                    log.info("✅ 输入成功!")
                    return True
            except Exception as e:
                log.warning(f"获取/输入 active_element 失败，重试: {e}")
            time.sleep(0.5)

        log.error("❌ 输入失败: 未找到可用的 active_element")
        return False

    def safe_click(self, locator_type, locator_value, timeout=5, max_retries=3):
        log.info(f"尝试安全点击: {locator_value}")
        for attempt in range(max_retries):
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.element_to_be_clickable((locator_type, locator_value))
                )
                element.click()
                log.info("✅ 点击成功！")
                return True
            except TimeoutException:
                log.warning(f"第 {attempt + 1} 次未找到 {locator_value}，尝试关闭弹窗")
                self.close_popups(max_rounds=1)
            except Exception as e:
                log.error(f"❌ 点击异常：{e}")
                return False

        log.error(f"❌ {max_retries} 轮后仍未找到 {locator_value}")
        return False

    def safe_send_keys(self, locator_type, locator_value, text, timeout=5, max_retries=3):
        log.info(f"尝试在 {locator_value} 输入文本: {text}")
        for attempt in range(max_retries):
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((locator_type, locator_value))
                )
                self.driver.execute_script("arguments[0].value = arguments[1];", element, text)
                log.info("✅ 输入成功！")
                return True
            except Exception:
                log.warning(f"第 {attempt + 1} 次未找到 {locator_value}，尝试关闭弹窗")
                self.close_popups()

        log.error(f"❌ {max_retries} 轮后仍未找到 {locator_value}")
        return False

_config = None

def load_config(path="config.yaml"):
    global _config
    if _config is None:
        with open(path, "r", encoding="utf-8") as f:
            _config = yaml.safe_load(f)
    return _config

def get_env(key, default=None):
    return os.environ.get(key, default)

def get_current_env():
    return get_env("APP_ENV", "local")

def get_config():
    cfg = load_config()
    env = get_current_env()
    env_cfg = cfg.get("environments", {}).get(env, {})
    merged = {**cfg, **env_cfg}
    return merged
