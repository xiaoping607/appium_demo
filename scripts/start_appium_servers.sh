
#!/bin/bash
# 针对单机多appium的场景

set -e

N=${DEVICE_NUMBER:-3}

echo "准备启动 $N 个 Appium Server"

# 第一轮：启动 N 个 Appium Server
for i in $(seq 0 $((N-1))); do
    P=$((4723+i))
    W=$((8100+i))

    echo "启动 Appium：端口 $P，WDA 端口 $W"

    nohup appium \
        -p "$P" \
        --driver-xcuitest-webdriveragent-port "$W" \
        --log "appium-$P.log" \
        >/dev/null 2>&1 < /dev/null &
done

# 第二轮：检查 N 个 Appium Server
for i in $(seq 0 $((N-1))); do
    P=$((4723+i))
    ok=0

    for j in $(seq 1 30); do
        echo "等待 Appium $P 就绪..."

        if curl -sf "http://127.0.0.1:$P/status" >/dev/null; then
            echo "Appium $P 已就绪"
            ok=1
            break
        fi

        sleep 2
    done

    if [ "$ok" -ne 1 ]; then
        echo "Appium $P 启动失败"
        cat "appium-$P.log"
        exit 1
    fi
done

echo "所有 Appium Server 启动成功！"
