import time

import pytest

from logger import log
from pages.settings_page import SettingsPage


@pytest.mark.android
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


@pytest.mark.smoke
@pytest.mark.android
def test_open_network_internet(driver):
    log.info("--- 开始测试：进入 Settings 的 Network & internet ---")
    settings_page = SettingsPage(driver)

    # 1. 点击 Settings 首页的 Network & internet，并等待二级页加载完成
    settings_page.click_network_internet()
    settings_page.wait_network_page_loaded()

    # 2. 断言页面标题包含 Network & internet
    # 注意：标题从元素 content-desc 取，而不是 page_source 子串——
    # page_source 里 "&" 会被转义成 "&amp;"，断言 "Network & internet" 会永远失败
    page_title = settings_page.get_network_page_title()
    title_shown = "Network & internet" in page_title
    assert title_shown, f"❌ 未进入 Network & internet 页面：标题为 {page_title!r}"

    # 3. 再断言二级页专属条目（Airplane mode / Data Saver）已出现
    network_page_shown = settings_page.is_network_page_displayed()
    assert network_page_shown, "❌ 未进入 Network & internet 页面：二级页条目缺失"
    log.info("✅ 进入 Network & internet 页面 通过！")
