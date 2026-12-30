import json
import os
import subprocess


# ci流程里准备多个模拟器，现在是单appium单job模式，每台服务器上只需要准备一台模拟器就行
def main():
    n = int(os.environ.get("DEVICE_NUMBER", "1"))
    raw = subprocess.check_output(
        ["xcrun", "simctl", "list", "devices", "available", "-j"], text=True
    )
    data = json.loads(raw)

    candidates = []
    for runtime, devices in data.get("devices", {}).items():
        if "iOS" not in runtime:
            continue
        for d in devices:
            name = d.get("name", "")
            if not d.get("isAvailable"):
                continue
            # 只要 iPhone，排除 iPad / Watch / TV / Vision
            if not name.startswith("iPhone"):
                continue
            candidates.append(
                {
                    "udid": d["udid"],
                    "name": name,
                    "state": d.get("state", "Shutdown"),
                    "runtime": runtime,
                }
            )

    target = os.environ.get("MATRIX_DEVICE")
    if target:
        candidates = [c for c in candidates if c["name"] == target]
        n = 1

    if len(candidates) < n:
        raise RuntimeError(f"可用 iPhone 模拟器只有 {len(candidates)} 台，不够 {n} 台")

    # 优先选已 Shutdown 的，方便启动
    candidates.sort(key=lambda x: 0 if x["state"] != "Booted" else 1)
    selected = candidates[:n]

    # 启动
    for item in selected:
        udid = item["udid"]
        boot_and_wait(udid)

    # 输出到 GITHUB_ENV（逗号分隔 UDID，及名称/版本）
    udids = ",".join(x["udid"] for x in selected)
    names = ",".join(x["name"] for x in selected)
    versions = ",".join(x["runtime"].split(".")[-1] for x in selected)

    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write(f"SIM_UDIDS={udids}\n")
        f.write(f"SIM_NAMES={names}\n")
        f.write(f"SIM_VERSIONS={versions}\n")

    print(f"✅ 已选择 {n} 台模拟器：")
    for x in selected:
        print(f"  - {x['name']} | {x['udid']} | {x['runtime']}")


def boot_and_wait(udid, timeout=600):
    # 先启动（如果已经 booted，忽略错误）
    subprocess.run(
        ["xcrun", "simctl", "boot", udid],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 用 bootstatus -b 等到真正启动完成，屏蔽大量进度输出
    try:
        subprocess.run(
            ["xcrun", "simctl", "bootstatus", udid, "-b"],
            check=True,
            timeout=timeout,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"模拟器 {udid} 在 {timeout}s 内未完成启动")

    return True


if __name__ == "__main__":
    main()
