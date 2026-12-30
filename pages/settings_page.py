from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from logger import log
from utils import SafeActions


class SettingsPage:
    # Settings 首页一级列表项 "Network & internet"：
    # 该行本身（LinearLayout）没有 resource-id，只有内部标题 TextView 是 android:id/title，
    # 且不同 Android 版本大小写不一致（Network & internet / Network & Internet），
    # 所以用 resource-id + contains(@text, "Network") 定位；首页含 Network 文本的只有这一项。
    # 点击 TextView 中心点即可触发整行点击，实测可正常进入二级页。
    NETWORK_INTERNET_ITEM = (
        AppiumBy.XPATH,
        '//*[@resource-id="android:id/title" and contains(@text, "Network")]',
    )
    # 只在 Network & internet 二级页出现的条目（Settings 首页没有），
    # 用来判断页面确实已经切换，避免只凭标题子串（首页也含同名文本）误判通过。
    # 注意：page_source 是 XML，`&` 会被转义成 `&amp;`（如 Hotspot & tethering 实际是
    # Hotspot &amp; tethering），所以这里的标记文本不能包含 `&`。
    NETWORK_PAGE_MARKERS = ("Airplane mode", "Data Saver")
    # 二级页标题：Android 12+ 的 Settings 标题在 collapsing_toolbar 的 content-desc 上
    # （text 为空），且 content-desc 取值不会被 XML 转义，能拿到真实的 "Network & internet"。
    # 实测 Android 17 (API 37) 模拟器的 resource-id 是单数 collapsing_toolbar，不是复数，
    # 所以这里用单数 id，写成 collapsing_toolbars 会一直超时找不到元素。
    NETWORK_PAGE_TITLE = (AppiumBy.ID, "com.android.settings:id/collapsing_toolbar")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.safe = SafeActions(self.driver)

    def click_network(self):
        print("页面类：点击 Network 按钮,先等待页面可点击")
        self.wait.until(
            EC.element_to_be_clickable((AppiumBy.XPATH, '//*[contains(@text, "Network")]'))
        )
        network_btn = self.driver.find_element(
            by=AppiumBy.XPATH, value='//*[contains(@text, "Network")]'
        )
        network_btn.click()

    def click_network_safely(self):
        print("页面类：尝试安全点击 Network 按钮...")
        try:
            # 等待最多 5 秒
            network_btn = self.wait.until(
                EC.element_to_be_clickable((AppiumBy.XPATH, '//*[contains(@text, "Network")]'))
            )
            network_btn.click()
            print("✅ 成功点击了 Network！")
            return True  # 成功返回 True

        except Exception as e:
            print(f"❌ 点击失败！可能是界面没加载出来。错误信息: {e}")
            # 补救措施：比如在这里截个图，或者按一下返回键退出
            # self.driver.back()
            return False  # 失败返回 False

    def click_bluetooth(self):
        print("页面类：点击 Bluetooth 按钮,先等待页面可点击")
        self.wait.until(
            EC.element_to_be_clickable((AppiumBy.XPATH, '//*[contains(@text, "Bluetooth")]'))
        )
        network_btn = self.driver.find_element(
            by=AppiumBy.XPATH, value='//*[contains(@text, "Bluetooth")]'
        )
        network_btn.click()

    def search(self, text):
        print("\n--- 测试：通用安全操作 ---")
        print("页面类：点击search输入框,输入文字，回车。先等待页面可点击")
        self.safe.safe_click(AppiumBy.ID, "com.android.settings:id/search_action_bar")
        self.safe.safe_send_keys(
            AppiumBy.ID,
            "com.google.android.settings.intelligence:id/open_search_view_edit_text",
            text,
        )

    def scroll_to_bottom(self):
        print("页面类：正在向下滑动屏幕...")
        # 获取屏幕的宽度和高度
        size = self.driver.get_window_size()
        start_x = size["width"] / 2
        start_y = size["height"] * 0.8  # 从屏幕底部 80% 的位置开始
        end_y = size["height"] * 0.2  # 滑动到屏幕顶部 20% 的位置

        # 执行滑动动作（从下往上滑，也就是让内容往下翻）
        self.driver.swipe(start_x, start_y, start_x, end_y, duration=800)
        print("滑动完成！")

    def get_page_source(self):
        return self.driver.page_source

    def click_network_internet(self):
        log.info("页面类：点击 Settings 首页的 Network & internet")
        self.wait.until(EC.element_to_be_clickable(self.NETWORK_INTERNET_ITEM))
        if not self.safe.safe_click(*self.NETWORK_INTERNET_ITEM):
            msg = "❌ 点击 Network & internet 失败"
            log.error(msg)
            raise AssertionError(msg)
        log.info("✅ 已点击 Network & internet")

    def get_network_page_title(self):
        """返回 Network & internet 二级页的工具栏标题（content-desc，未做 XML 转义）"""
        try:
            element = self.wait.until(EC.presence_of_element_located(self.NETWORK_PAGE_TITLE))
        except TimeoutException:
            msg = f"❌ 未找到页面标题元素: {self.NETWORK_PAGE_TITLE[1]}"
            log.error(msg)
            raise AssertionError(msg) from None
        # content-desc 不会被 XML 转义；老版本 Android 标题也可能在 text 上，做个兜底
        title = element.get_attribute("content-desc") or element.text or ""
        log.info(f"Network & internet 页面标题: {title}")
        return title

    def is_network_page_displayed(self):
        """Network & internet 二级页是否已展示：检查只在二级页出现的条目"""
        shown = self._is_network_page_source(self.driver)
        if shown:
            log.info("✅ Network & internet 页面条目已显示")
        else:
            log.error(f"❌ Network & internet 页面条目缺失: {list(self.NETWORK_PAGE_MARKERS)}")
        return shown

    def _is_network_page_source(self, driver):
        source = driver.page_source or ""
        return all(marker in source for marker in self.NETWORK_PAGE_MARKERS)

    def wait_network_page_loaded(self):
        """等待进入 Network & internet 二级页（出现二级页条目），超时抛 AssertionError"""
        log.info("等待 Network & internet 页面加载（出现二级页条目）")
        try:
            self.wait.until(self._is_network_page_source)
        except TimeoutException:
            msg = (
                "❌ 等待 Network & internet 页面超时，"
                f"未出现条目: {list(self.NETWORK_PAGE_MARKERS)}"
            )
            log.error(msg)
            raise AssertionError(msg) from None
        log.info("✅ Network & internet 页面已加载")
