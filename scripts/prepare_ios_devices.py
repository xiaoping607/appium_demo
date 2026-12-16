import json
import os
import subprocess
import sys

def main():
    n = int(os.environ.get("DEVICE_NUMBER", "1"))
    raw = subprocess.check_output(
        ["xcrun", "simctl", "list", "devices", "available", "-j"],
        text=True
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
            candidates.append({
                "udid": d["udid"],
                "name": name,
                "state": d.get("state", "Shutdown"),
                "runtime": runtime,
            })

    if len(candidates) < n:
        raise RuntimeError(f"可用 iPhone 模拟器只有 {len(candidates)} 台，不够 {n} 台")

    # 优先选已 Shutdown 的，方便启动
    candidates.sort(key=lambda x: 0 if x["state"] != "Booted" else 1)
    selected = candidates[:n]

    # 启动
    for item in selected:
        udid = item["udid"]
        subprocess.run(["xcrun", "simctl", "boot", udid], check=False)
    for item in selected:
        subprocess.run(["xcrun", "simctl", "bootstatus", item["udid"], "-b"], check=True, timeout=300)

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

if __name__ == "__main__":
    main()