# utils.py
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from logger import log
import time
import functools
import time
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from logger import log

# 定义我们常见的弹窗列表（提前写死，全局通用）
COMMON_POPUPS = [
    (AppiumBy.XPATH, '//*[@text="No thanks" or @text="Dismiss"]'),
    (AppiumBy.XPATH, '//*[contains(@text, "Agree and continue")]'),
    (AppiumBy.ID, 'com.android.permissioncontroller:id/permission_allow_button'),
    (AppiumBy.ID, 'com.android.permissioncontroller:id/permission_deny_button'),
    (AppiumBy.XPATH, '//android.widget.Button[@resource-id="android:id/button2"]')
]

def catch_popups(func):
    """这是一个装饰器：在调用任何操作前，先检查弹窗"""
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        # 极短时间（0.5秒）检查一次弹窗，如果有就点掉
        for locator_type, locator_value in COMMON_POPUPS:
            try:
                element = WebDriverWait(self.driver, 0.5).until(
                    EC.element_to_be_clickable((locator_type, locator_value))
                )
                element.click()
                log.info(f"⚡ 拦截并关闭了突发弹窗: {locator_value}")
                time.sleep(3) # 点完停顿一下
            except:
                pass # 没弹窗就不管
        # 清理完弹窗后，执行原本的点击/输入操作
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

    @catch_popups
    def safe_send_keys_to_active(self, text, timeout=10):
        try:
            log.info(f"尝试向当前焦点元素输入文本: {text}")
            # 等待键盘/焦点就绪（可选，简单等待即可）
            self.wait.until(lambda d: d.switch_to.active_element is not None)
            self.driver.switch_to.active_element.send_keys(text)
            log.info("✅ 输入成功！")
            return True
        except Exception as e:
            log.error(f"❌ 输入失败: {e}")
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

def get_config():
    return load_config()

def get_env(key, default=None):
    return os.environ.get(key, default)