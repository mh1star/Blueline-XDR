import csv, json, random
from pathlib import Path

random.seed(42)
scenarios = [
    ("Malware Execution", ["powershell.exe -enc ...", "cmd.exe /c ...", "mshta.exe ...", "wscript.exe ..."], ["powershell.exe", "cmd.exe", "mshta.exe", "wscript.exe"], [4444, 8080, 443, 80], ["execution", "dropper"], ["high", "critical"]),
    ("Privilege Escalation", ["rundll32.exe ...", "reg.exe add ...", "schtasks.exe /create ...", "sc.exe config ..."], ["rundll32.exe", "reg.exe", "schtasks.exe", "sc.exe"], [445, 135, 389, 0], ["priv-esc", "persistence"], ["high", "critical"]),
    ("Lateral Movement", ["psexec.exe ...", "wmic.exe ...", "ssh.exe ...", "mstsc.exe ..."], ["psexec.exe", "wmic.exe", "ssh.exe", "mstsc.exe"], [445, 135, 22, 3389], ["lateral-movement", "remote-exec"], ["medium", "high", "critical"]),
    ("Data Exfiltration", ["tar.exe -czf ...", "rclone.exe copy ...", "curl.exe -X POST ...", "scp.exe -P 2222 ..."], ["tar.exe", "rclone.exe", "curl.exe", "scp.exe"], [443, 8443, 2222, 21], ["exfiltration", "archive"], ["high", "critical"]),
    ("C2", ["powershell.exe -c ...", "python3.exe -c ...", "svchost.exe -k ...", "curl.exe -s ..."], ["powershell.exe", "python3.exe", "svchost.exe", "curl.exe"], [4443, 9001, 443, 8081], ["c2", "beacon"], ["high", "critical"]),
    ("Benign Anomaly", ["MpCmdRun.exe -SignatureUpdate", "wuauclt.exe /DetectNow", "robocopy.exe ...", "git.exe pull ..."], ["MpCmdRun.exe", "wuauclt.exe", "robocopy.exe", "git.exe"], [443, 80, 0, 9418], ["benign-anomaly", "routine-admin"], ["low", "info", "medium"]),
]

records = []
for i in range(1, 1201):
    cat, cmds, procs, ports, tags, sevs = scenarios[(i - 1) % len(scenarios)]
    records.append({
        "id": f"ALT-{i:04d}",
        "command_line": random.choice(cmds),
        "process_name": random.choice(procs),
        "port": random.choice(ports),
        "ip": f"10.{random.randint(0, 25)}.{random.randint(1, 254)}.{random.randint(1, 254)}",
        "tags": tags,
        "severity": random.choice(sevs),
        "category": cat,
        "source": "synthetic-week2"
    })

out = Path("BlueLineXDR/ai-module/data")
(out / "synthetic_alerts_1200.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
with (out / "synthetic_alerts_1200.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "command_line", "process_name", "port", "ip", "tags", "severity", "category", "source"])
    w.writeheader()
    for r in records:
        row = dict(r)
        row["tags"] = "|".join(r["tags"])
        w.writerow(row)
print("Generated 1200 alerts")
