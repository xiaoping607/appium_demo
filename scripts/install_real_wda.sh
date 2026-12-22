#!/bin/bash
set -e

DEVICE_UDID="$1"
APP=$(find ~/Library/Developer/Xcode/DerivedData -path "*/Debug-iphoneos/WebDriverAgentRunner-Runner.app" -type d | head -1)

if [ -z "$APP" ]; then
  echo "❌ 未找到 WebDriverAgentRunner-Runner.app，请先用 Xcode Product -> Test 构建一次"
  exit 1
fi

echo "找到 WDA: $APP"

rm -rf "$APP/Frameworks/XC"*.framework
rm -f "$APP/Frameworks/libXCTestSwiftSupport.dylib"
rm -rf "$APP/Frameworks/Testing.framework"

echo "已清理内嵌 XC 框架"

xcrun devicectl device install app --device "$DEVICE_UDID" "$APP"
echo "✅ WDA 已重新安装到 $DEVICE_UDID"