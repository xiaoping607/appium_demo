from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils import SafeActions

class SettingsPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.safe = SafeActions(self.driver)
        
    def click_network(self):
        print("页面类：点击 Network 按钮,先等待页面可点击")
        self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH,'//*[contains(@text, "Network")]')))
        network_btn = self.driver.find_element(by=AppiumBy.XPATH, value='//*[contains(@text, "Network")]')
        network_btn.click()

    def click_network_safely(self):
        print("页面类：尝试安全点击 Network 按钮...")
        try:
            # 等待最多 5 秒
            network_btn = self.wait.until(
                EC.element_to_be_clickable((AppiumBy.XPATH, '删我//*[contains(@text, "Network")]'))
            )
            network_btn.click()
            print("✅ 成功点击了 Network！")
            return True # 成功返回 True
            
        except Exception as e:
            print(f"❌ 点击失败！可能是界面没加载出来。错误信息: {e}")
            # 补救措施：比如在这里截个图，或者按一下返回键退出
            # self.driver.back() 
            return False # 失败返回 False

    def click_bluetooth(self):
        print("页面类：点击 Bluetooth 按钮,先等待页面可点击")
        self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH,'//*[contains(@text, "Bluetooth")]')))
        network_btn = self.driver.find_element(by=AppiumBy.XPATH, value='//*[contains(@text, "Bluetooth")]')
        network_btn.click()

    def search(self, text):
        print("\n--- 测试：通用安全操作 ---")
        print("页面类：点击search输入框,输入文字，回车。先等待页面可点击")
        self.safe.safe_click(AppiumBy.ID,'com.android.settings:id/search_action_bar')      
        self.safe.safe_send_keys(AppiumBy.ID,'com.google.android.settings.intelligence:id/open_search_view_edit_text', text)

    def scroll_to_bottom(self):
        print("页面类：正在向下滑动屏幕...")
        # 获取屏幕的宽度和高度
        size = self.driver.get_window_size()
        start_x = size['width'] / 2
        start_y = size['height'] * 0.8  # 从屏幕底部 80% 的位置开始
        end_y = size['height'] * 0.2    # 滑动到屏幕顶部 20% 的位置

        # 执行滑动动作（从下往上滑，也就是让内容往下翻）
        self.driver.swipe(start_x, start_y, start_x, end_y, duration=800)
        print("滑动完成！")
        
    def get_page_source(self):
        return self.driver.page_source