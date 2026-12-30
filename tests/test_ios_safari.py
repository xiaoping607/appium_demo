import pytest

from logger import log
from pages.safari_page import SafariPage


@pytest.mark.flaky(reruns=1, reruns_delay=3)
@pytest.mark.smoke
@pytest.mark.ios
# 注意：这里通过 parametrize 传参，让 conftest 知道要启动 iOS 环境
@pytest.mark.parametrize(
    "keyword, expected_text", [("appium", "Welcome")]
)  # 列表中加("selenium", "硒")来参数化
@pytest.mark.parametrize("driver", [{"platform": "iOS"}], indirect=True)
def test_ios_safari(driver, keyword, expected_text):
    log.info("--- 开始测试 iOS Safari ---")
    log.info("打开safari浏览器")
    safari_page = SafariPage(driver)
    safari_page.open_url(safari_page.configs["test_data"].get("baidu_url", "https://www.baidu.com"))

    log.info("切换到webview框架，方便进行网页内的元素定位")
    safari_page.switch_to_webview()

    log.info("在百度搜索页面输入关键字，点击搜索按钮")
    safari_page.search_in_baidu(keyword)

    safari_page.wait_search_result(expected_text)
    log.info("✅ iOS Safari 测试通过！")

    safari_page.scroll_down(800)
    safari_page.switch_to_native()
    safari_page.click_back()
    safari_page.switch_to_webview()
    # 回到首页或结果页，断言页面包含百度相关文本
    assert "百度" in driver.page_source or "baidu" in driver.page_source.lower()
