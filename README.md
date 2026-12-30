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

不同环境下运行脚本，读取配置不同，在config.yaml里
1. 本地运行：直接跑pytest tests/test_ios_safari.py -s
2. 本地调试：vscode添加调试文件.vscode/launch.json，断点看问题
3. ci运行：github每次push触发流水线，配置文件.github/workflows/appium-ci.yml
4. github上手动触发流水线，配置文件为ios-real-smoke.yml，适合快速跑一次真机ci场景，只跑核心用例
5. 本地真机运行：跑APP_ENV=real pytest tests/test_ios_safari.py -s，适用代码改动后测试正确性。


真机测试注意：
1. 真机运行：`APP_ENV=real pytest tests/test_ios_safari.py -s`
2. iOS 27 真机需要 RemoteXPC 隧道：先执行
   `sudo appium driver run xcuitest tunnel-creation`
   保持窗口不关；可用 `curl -s http://localhost:42314/remotexpc/tunnels` 确认 `activeTunnels >= 1`
3. 启动 Appium 前设置：`export APPIUM_XCUITEST_PREFER_DEVICECTL=true`，再 `appium --port 4723`
4. 跑之前关闭 Mac Safari 的 Web Inspector（所有真机调试窗口），避免抢占 WebView 调试通道
5. 若用 Xcode 手动安装 WDA，安装前删除 `WebDriverAgentRunner-Runner.app/Frameworks` 下的
   `XC*.framework`、`libXCTestSwiftSupport.dylib`、`Testing.framework`，
   否则 `usePreinstalledWDA` 可能启动后未就绪就退出
6. 重新安装 WDA：
   ```bash
   APP="/path/to/DerivedData/.../Debug-iphoneos/WebDriverAgentRunner-Runner.app"
   rm -rf "$APP/Frameworks/XC"*.framework
   rm -f "$APP/Frameworks/libXCTestSwiftSupport.dylib"
   rm -rf "$APP/Frameworks/Testing.framework"
   xcrun devicectl device install app --device 00008140-001C31E82202801C "$APP"
   这里的 00008140-001C31E82202801C 是 RemoteXPC 隧道里的 UDID（可用 curl http://localhost:42314/remotexpc/tunnels 查看），不是 devicectl list devices 显示的 CoreDevice Identifier。


   真机wda安装步骤：
   1. 手动运行appium driver run xcuitest open-wda
   2. 在wda界面上选择webDriverAgentRunner,找到Signing & Capabilities，填写上apple id（328368862@qq.com）和Bundle Identifier(com.xiaoping.WebDriverAgentRunner)
   3. 点击左上角run，按照提示设置iphone
   4. 点击上方Product-test，按照提示设置iphone
   5. 然后删除手动安装wda会一并安装的framework文件：
      a.找app的路径：find ~/Library/Developer/Xcode/DerivedData -name "WebDriverAgentRunner-Runner.app" -type d
      b.删除路径下的文件：
         APP="上个语句的返回结果"
         ls "$APP"
         rm -rf "$APP/Frameworks/XC"*.framework
         rm -f "$APP/Frameworks/libXCTestSwiftSupport.dylib"
         rm -rf "$APP/Frameworks/Testing.framework"
      c.将电脑内无framework版本的wda安装覆盖iphone里的版本：
         xcrun devicectl device install app --device 00008140-001C31E82202801C "$APP"
      d.此时就可以跑用例了
   6. 免费账号 + Appium 自动构建 WDA 这条路走不通。一定会报65错误。

