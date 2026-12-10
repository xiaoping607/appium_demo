# Appium 自动化测试框架实战

基于 Python + Appium + Pytest + PO 模式搭建的移动端自动化测试框架。

## 🛠️ 技术栈
- **Appium** (UiAutomator2 驱动)
- **Python 3**
- **Pytest** (测试执行与参数化)
- **Appium Inspector** (元素定位)
- **Logging** (日志记录)
- **Allure/HTML** (测试报告)

## 📁 项目结构
```text
Appium test/
├── assets/             # 存放图片等静态资源
├── logs/               # 自动生成的日志文件夹
├── pages/              # 页面对象 (PO 模式)
│   ├── __init__.py
│   ├── base_page.py    # (可选) 页面基类
│   └── settings_page.py
├── screenshots/        # 失败自动截图
├── tests/              # 测试用例
│   ├── __init__.py
│   └── test_settings.py
├── utils.py            # 通用工具 (SafeActions 封装)
├── logger.py           # 日志配置
├── conftest.py         # Pytest 夹具与全局配置
├── data.yaml           # 测试数据
├── requirements.txt    # 依赖包
└── README.md