# utils.py
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from logger import log
import time
import functools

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

def catch_popups(func):
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        driver = self.driver
        context = getattr(driver, "current_context", "NATIVE_APP")
        platform = getattr(driver, "capabilities", {}).get("platformName", "")

        # 原生 alert
        if context == "NATIVE_APP":
            try:
                alert = driver.switch_to.alert
                log.info(f"发现原生弹窗: {alert.text}")
                alert.accept()
                time.sleep(1)
            except Exception:
                pass

        for locator_type, locator_value in COMMON_POPUPS:
            # 过滤：Android ID 只给 Android，iOS predicate 只给 iOS，CSS/XPath 只在 WebView
            if context == "NATIVE_APP":
                if platform == "iOS" and locator_type == AppiumBy.ID:
                    continue
                if platform == "Android" and locator_type == AppiumBy.IOS_PREDICATE:
                    continue
                if locator_type in (AppiumBy.CSS_SELECTOR, AppiumBy.XPATH):
                    continue
            else:
                if locator_type in (AppiumBy.ID):
                    continue

            try:
                element = WebDriverWait(driver, 1).until(EC.element_to_be_clickable((locator_type, locator_value)))
                element.click()
                log.info(f"拦截并关闭了突发弹窗: {locator_value}")
                time.sleep(1)
                break
            except Exception:
                continue

        return func(self, *args, **kwargs)
    return wrapper

class SafeActions:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 10)

    @catch_popups
    def safe_click(self, locator_type, locator_value, timeout=10):
        """万能安全点击：找不到元素不崩溃，返回 False"""
        try:
            log.info(f"尝试安全点击: {locator_value}") 
            # 等待元素可点击
            element = WebDriverWait(self.driver, timeout).until(EC.element_to_be_clickable((locator_type, locator_value)))
            element.click()
            log.info("✅ 点击成功！")
            return True
        except TimeoutException:
            log.warning(f"⚠️ 超时：元素 {locator_value} 未出现，跳过点击。")
            return False
        except Exception as e:
            log.error(f"❌ 点击异常：{e}")
            return False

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
        
    @catch_popups
    def safe_send_keys(self, locator_type, locator_value, text):
        try:
            log.info(f"尝试在 {locator_value} 输入文本: {text}")
            # 1. 先拿到元素
            element = self.wait.until(EC.presence_of_element_located((locator_type, locator_value)))
            
            # 2. 用 JS 直接强行赋值，绕过所有点击拦截和焦点问题
            self.driver.execute_script("arguments[0].value = arguments[1];", element, text)
            
            # 3. 可选：有时候有些网页需要触发一下 input 事件，百度不需要，但留着更稳
            # self.driver.execute_script("arguments[0].dispatchEvent(new Event('input'));", element)
            
            log.info("✅ 输入成功！")
            return True
        except Exception as e:
            log.error(f"❌ 输入失败：{e}")
            return False

import os
import yaml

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
