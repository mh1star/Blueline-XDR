# Week 2 Deliverables - Engineer E7 (AI Module)
Project: BlueLine-XDR
Branch: engineer-e7-ai

## 1. Synthetic Initial Dataset (1,200 Alerts)
- Files: BlueLineXDR/ai-module/data/synthetic_alerts_1200.json & .csv
- Features: command_line, process_name, port, ip, tags, severity, category
- 6 Categories (200 each): Malware Execution, Privilege Escalation, Lateral Movement, Data Exfiltration, C2, Benign Anomaly
- Note: Synthetic/initial dataset for structural testing only; replace with lab operational data before claiming benchmark accuracy.

## 2. AI Engine Service (Port 8005)
- Endpoints: GET /health, GET /alerts, POST /classify
- Running on http://localhost:8005

## 3. SOC Command Center Wireframe (RTL)
- RTL layout direction (dir="rtl") with clear Latin identifiers/IPs/process names (NFR-22)
- Incident details and action accessible within at most 2 steps (NFR-23)
- Severity shown using both color badge and explicit text label (NFR-24)
