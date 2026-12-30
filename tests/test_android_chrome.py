import pytest

from logger import log
from pages.chrome_page import ChromePage


@pytest.mark.flaky(reruns=0, reruns_delay=3)
@pytest.mark.smoke
@pytest.mark.android
@pytest.mark.parametrize("keyword, expected_text", [("appium", "Welcome")])
@pytest.mark.parametrize("driver", [{"platform": "Android", "app": "chrome"}], indirect=True)
def test_android_chrome(driver, keyword, expected_text):
    log.info("--- 开始测试 Android Chrome ---")
    chrome_page = ChromePage(driver)
    chrome_page.open_url(chrome_page.configs["test_data"].get("baidu_url", "https://www.baidu.com"))

    chrome_page.switch_to_webview()
    chrome_page.search_in_baidu(keyword)
    chrome_page.wait_search_result(expected_text)
    log.info("✅ Android Chrome 测试通过！")
