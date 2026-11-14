# 🛡️ BlueLineXDR — الهيكلية الكاملة والشاملة للمشروع

> [!IMPORTANT]
> هذه الوثيقة تمثل الخطة التنفيذية الكاملة لمشروع **BlueLineXDR** — منصة مفتوحة المصدر للكشف والاستجابة الممتدة (XDR) والتحري الجنائي الرقمي، مع ميزة **الذكاء الاصطناعي** المضافة حديثاً. الخطة مقسمة على **7 مهندسين** عبر **16 أسبوعاً** (4 أشهر).

---

## 📋 فهرس الوثيقة

1. [نظرة عامة على المشروع](#1-نظرة-عامة-على-المشروع)
2. [المعمارية الطبقية](#2-المعمارية-الطبقية)
3. [هيكل المستودع البرمجي](#3-هيكل-المستودع-البرمجي)
4. [توزيع الأدوار على المهندسين السبعة](#4-توزيع-الأدوار-على-المهندسين-السبعة)
5. [الخطة الأسبوعية التفصيلية](#5-الخطة-الأسبوعية-التفصيلية)
6. [وصف المهام التفصيلي لكل مهندس](#6-وصف-المهام-التفصيلي-لكل-مهندس)
7. [مصفوفة التبعيات ومنع التضارب](#7-مصفوفة-التبعيات-ومنع-التضارب)
8. [بروتوكولات التكامل بين الفرق](#8-بروتوكولات-التكامل-بين-الفرق)
9. [معايير الجودة والقبول](#9-معايير-الجودة-والقبول)

---

## 1. نظرة عامة على المشروع

### 1.1 وصف المشروع
**BlueLineXDR** هي منصة XDR مفتوحة المصدر تعمل على Docker، تجمع القياسات الأمنية من:
- نقاط النهاية (Wazuh, Velociraptor, FleetDM/osquery)
- الشبكة (Suricata, Arkime)
- السجالات (OpenSearch)
- استخبارات التهديد (MISP)
- إدارة الحالات (TheHive)
- التحليل (Cortex)
- الأتمتة (Shuffle, n8n)
- محاكاة الخصوم (Caldera)
- التحري الجنائي الرقمي (CyberChef)
- إدارة الحاويات (Portainer)
- **الذكاء الاصطناعي** (AI Assistant للتصنيف والتحليل والتوصيات)

### 1.2 فريق العمل

| الرمز | الاسم | الدور الرئيسي |
|-------|-------|---------------|
| **E1** | شهاب الدين محمد علي الدواء | **قائد المشروع + البنية التحتية والحاويات** |
| **E2** | نبراس امجد المسني | **محور نقاط النهاية والكشف** |
| **E3** | محمد علي طاهر محمد مهدي | **محور الشبكة والسجلات** |
| **E4** | زكريا محمد الحيدري | **محور التحري الجنائي الرقمي** |
| **E5** | احمد عقيل المنج | **الأتمتة وسير العمل** |
| **E6** | محمد علي شماخ | **استخبارات التهديد وإدارة الحالات** |
| **E7** | محمد محمد عابد | **الذكاء الاصطناعي والواجهات ولوحات التحكم** |

---

## 2. المعمارية الطبقية

```mermaid
flowchart TD
    subgraph L1["الطبقة 1: جمع القياسات (Collection Layer)"]
        W["Wazuh Agent"]
        S["Suricata"]
        V["Velociraptor"]
        F["FleetDM/osquery"]
        SL["Syslog/Beats"]
    end

    subgraph L2["الطبقة 2: التخزين والتطبيع (Storage & Normalization)"]
        OS["OpenSearch"]
        DB["PostgreSQL/SQLite"]
    end

    subgraph L3["الطبقة 3: التحليل والارتباط (Analysis & Correlation)"]
        WM["Wazuh Manager"]
        AR["Arkime"]
        CX["Cortex Analyzers"]
        AI["🤖 AI Engine"]
    end

    subgraph L4["الطبقة 4: التحري الجنائي (Digital Forensics Hub)"]
        FH["Forensics Hub"]
        CC["CyberChef"]
        RE["محرك التوجيه (Routing Engine)"]
    end

    subgraph L5["الطبقة 5: الاستجابة والأتمتة (Response & Automation)"]
        TH["TheHive"]
        SH["Shuffle SOAR"]
        N8["n8n"]
        CA["Caldera"]
    end

    subgraph L6["الطبقة 6: التقارير والعرض (Reporting & Presentation)"]
        DA["SOC Dashboard"]
        RP["التقارير الآلية"]
        MI["MISP"]
        NAV["ATT&CK Navigator"]
    end

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
    AI -.->|تصنيف ذكي| L4
    AI -.->|توصيات| L5
    AI -.->|ملخصات| L6
```

### 2.1 خريطة الشبكات الداخلية

| الشبكة | الاسم | الغرض | النطاق |
|--------|-------|-------|--------|
| `mgmt_net` | شبكة الإدارة | Portainer + SSH | `172.20.0.0/24` |
| `collection_net` | شبكة الجمع | Agents ↔ Managers | `172.20.1.0/24` |
| `analysis_net` | شبكة التحليل | OpenSearch + Cortex + AI | `172.20.2.0/24` |
| `forensics_net` | شبكة التحري | Forensics Hub + CyberChef | `172.20.3.0/24` |
| `response_net` | شبكة الاستجابة | TheHive + Shuffle + n8n | `172.20.4.0/24` |
| `frontend_net` | شبكة الواجهة | Dashboard + Reports | `172.20.5.0/24` |
| `simul_net` | شبكة المحاكاة | Caldera + أجهزة الاختبار | `172.20.6.0/24` |

---

## 3. هيكل المستودع البرمجي

```
BlueLineXDR/
├── 📄 docker-compose.yml                # التشغيل الرئيسي
├── 📄 docker-compose.override.yml       # إعدادات التطوير
├── 📄 .env.example                      # متغيرات البيئة النموذجية
├── 📄 Makefile                          # أوامر مختصرة
├── 📄 README.md
├── 📄 LICENSE (GPLv3)
│
├── 📁 infrastructure/                   # E1: البنية التحتية
│   ├── 📁 docker/
│   │   ├── 📁 wazuh/
│   │   │   ├── Dockerfile
│   │   │   ├── ossec.conf
│   │   │   └── rules/
│   │   ├── 📁 suricata/
│   │   │   ├── Dockerfile
│   │   │   ├── suricata.yaml
│   │   │   └── rules/
│   │   ├── 📁 opensearch/
│   │   │   ├── Dockerfile
│   │   │   └── opensearch.yml
│   │   ├── 📁 thehive/
│   │   │   ├── Dockerfile
│   │   │   └── application.conf
│   │   ├── 📁 cortex/
│   │   │   ├── Dockerfile
│   │   │   └── application.conf
│   │   ├── 📁 misp/
│   │   │   └── docker-compose.misp.yml
│   │   ├── 📁 shuffle/
│   │   │   └── docker-compose.shuffle.yml
│   │   ├── 📁 n8n/
│   │   │   └── Dockerfile
│   │   ├── 📁 velociraptor/
│   │   │   ├── Dockerfile
│   │   │   └── server.config.yaml
│   │   ├── 📁 fleetdm/
│   │   │   └── Dockerfile
│   │   ├── 📁 arkime/
│   │   │   ├── Dockerfile
│   │   │   └── config.ini
│   │   ├── 📁 caldera/
│   │   │   └── Dockerfile
│   │   ├── 📁 cyberchef/
│   │   │   └── Dockerfile
│   │   ├── 📁 portainer/
│   │   │   └── docker-compose.portainer.yml
│   │   ├── 📁 evebox/
│   │   │   └── Dockerfile
│   │   └── 📁 ai-engine/               # NEW: AI
│   │       ├── Dockerfile
│   │       └── requirements.txt
│   ├── 📁 networks/
│   │   └── networks.yml
│   ├── 📁 volumes/
│   │   └── volumes.yml
│   ├── 📁 certs/
│   │   └── generate-certs.sh
│   └── 📁 scripts/
│       ├── deploy.sh
│       ├── healthcheck.sh
│       └── backup.sh
│
├── 📁 platform-core/                    # E1 + E5: النواة المشتركة
│   ├── 📁 data-model/
│   │   ├── 📄 schema.sql               # PostgreSQL schema
│   │   ├── 📄 models.py                # ORM models
│   │   ├── 📄 enums.py                 # artifact types, severity, etc.
│   │   └── 📄 migrations/
│   ├── 📁 api-gateway/
│   │   ├── 📄 main.py                  # FastAPI entry
│   │   ├── 📁 routers/
│   │   │   ├── cases.py
│   │   │   ├── artifacts.py
│   │   │   ├── forensics.py
│   │   │   ├── intel.py
│   │   │   ├── response.py
│   │   │   ├── ai.py                   # NEW: AI endpoints
│   │   │   └── audit.py
│   │   ├── 📁 middleware/
│   │   │   ├── auth.py
│   │   │   ├── rbac.py
│   │   │   └── audit_log.py
│   │   └── 📁 schemas/
│   │       ├── case_schema.py
│   │       ├── artifact_schema.py
│   │       └── ai_schema.py            # NEW
│   ├── 📁 auth/
│   │   ├── jwt_handler.py
│   │   ├── rbac_policies.py
│   │   └── consent_validator.py
│   └── 📁 shared/
│       ├── config.py
│       ├── logger.py
│       ├── hash_utils.py               # SHA-256
│       └── time_utils.py               # UTC normalization
│
├── 📁 endpoint-module/                  # E2: نقاط النهاية
│   ├── 📁 wazuh-connector/
│   │   ├── connector.py
│   │   ├── rule_mapper.py
│   │   └── alert_normalizer.py
│   ├── 📁 velociraptor-connector/
│   │   ├── connector.py
│   │   ├── vql_queries/
│   │   └── artifact_collector.py
│   ├── 📁 fleet-connector/
│   │   ├── connector.py
│   │   └── osquery_packs/
│   ├── 📁 detection-rules/
│   │   ├── 📁 sigma/
│   │   ├── 📁 yara/
│   │   └── 📁 custom/
│   │       ├── process_execution.yml
│   │       ├── persistence.yml
│   │       ├── credential_theft.yml
│   │       ├── lateral_movement.yml
│   │       ├── c2_channel.yml
│   │       └── defense_evasion.yml
│   └── 📁 tests/
│
├── 📁 network-module/                   # E3: الشبكة
│   ├── 📁 suricata-connector/
│   │   ├── connector.py
│   │   ├── eve_parser.py
│   │   └── rule_updater.py
│   ├── 📁 arkime-connector/
│   │   ├── connector.py
│   │   └── pcap_handler.py
│   ├── 📁 evebox-connector/
│   │   ├── connector.py
│   │   └── alert_forwarder.py
│   ├── 📁 log-pipeline/
│   │   ├── opensearch_indexer.py
│   │   ├── log_normalizer.py
│   │   ├── timestamp_normalizer.py      # UTC
│   │   └── index_templates/
│   └── 📁 tests/
│
├── 📁 forensics-module/                 # E4: التحري الجنائي
│   ├── 📁 forensics-hub/
│   │   ├── hub_controller.py
│   │   ├── session_manager.py
│   │   └── consent_checker.py
│   ├── 📁 evidence-collector/
│   │   ├── volatility_order.py          # خوارزمية 10 مراحل
│   │   ├── memory_collector.py
│   │   ├── process_collector.py
│   │   ├── network_collector.py
│   │   ├── registry_collector.py
│   │   ├── log_collector.py
│   │   └── file_collector.py
│   ├── 📁 sub-artifact-extractor/
│   │   ├── extractor.py
│   │   ├── type_classifier.py
│   │   └── parent_linker.py             # ربط بالعينة الأم
│   ├── 📁 chain-of-custody/
│   │   ├── custody_logger.py
│   │   ├── hash_verifier.py             # SHA-256
│   │   └── provenance_tracker.py
│   ├── 📁 cyberchef-connector/
│   │   ├── connector.py
│   │   └── recipe_templates/
│   └── 📁 tests/
│
├── 📁 automation-module/                # E5: الأتمتة
│   ├── 📁 routing-engine/
│   │   ├── router.py                    # خوارزمية التوجيه الرئيسية
│   │   ├── rule_evaluator.py            # evaluate(artifact, rules)
│   │   ├── rule_store.py
│   │   └── fallback_handler.py          # → case_mgmt
│   ├── 📁 incident-workflow/
│   │   ├── workflow_engine.py           # 13 خطوة
│   │   ├── stage_auto.py                # خطوات 1-5
│   │   ├── stage_forensics.py           # خطوة 6
│   │   ├── stage_analysis.py            # خطوات 7-8
│   │   ├── stage_classification.py      # خطوة 9
│   │   ├── stage_decision.py            # خطوات 10-11 HITL
│   │   └── stage_governance.py          # خطوات 12-13
│   ├── 📁 shuffle-connector/
│   │   ├── connector.py
│   │   └── playbooks/
│   │       ├── isolate_host.json
│   │       ├── block_ip.json
│   │       ├── disable_account.json
│   │       └── enrich_ioc.json
│   ├── 📁 n8n-connector/
│   │   ├── connector.py
│   │   └── workflows/
│   │       ├── daily_report.json
│   │       ├── weekly_summary.json
│   │       └── alert_escalation.json
│   ├── 📁 approval-system/
│   │   ├── approval_handler.py          # Human-in-the-Loop
│   │   ├── timeout_handler.py
│   │   └── audit_recorder.py
│   └── 📁 tests/
│
├── 📁 intel-module/                     # E6: استخبارات التهديد
│   ├── 📁 misp-connector/
│   │   ├── connector.py
│   │   ├── ioc_sync.py
│   │   ├── feed_manager.py
│   │   └── event_publisher.py
│   ├── 📁 thehive-connector/
│   │   ├── connector.py
│   │   ├── case_manager.py
│   │   ├── observable_handler.py
│   │   └── alert_handler.py
│   ├── 📁 cortex-connector/
│   │   ├── connector.py
│   │   ├── analyzer_runner.py
│   │   └── responder_runner.py
│   ├── 📁 enrichment/
│   │   ├── enrichment_pipeline.py
│   │   ├── reputation_checker.py
│   │   └── ioc_correlator.py
│   ├── 📁 caldera-connector/
│   │   ├── connector.py
│   │   ├── adversary_profiles/
│   │   └── operation_runner.py
│   ├── 📁 attack-navigator/
│   │   ├── coverage_mapper.py
│   │   └── layer_generator.py
│   └── 📁 tests/
│
├── 📁 ai-module/                        # E7: الذكاء الاصطناعي (جديد)
│   ├── 📁 classification/
│   │   ├── alert_classifier.py          # تصنيف التنبيهات بالذكاء الاصطناعي
│   │   ├── severity_predictor.py        # تقدير الخطورة
│   │   └── false_positive_detector.py   # كشف الإنذارات الكاذبة
│   ├── 📁 nlp/
│   │   ├── report_summarizer.py         # تلخيص التقارير
│   │   ├── incident_narrator.py         # وصف الحادثة بلغة طبيعية
│   │   └── query_assistant.py           # مساعد البحث
│   ├── 📁 anomaly-detection/
│   │   ├── baseline_builder.py          # بناء خط الأساس
│   │   ├── anomaly_scorer.py            # تسجيل الشذوذ
│   │   └── behavior_analyzer.py         # تحليل السلوك
│   ├── 📁 recommendation/
│   │   ├── response_recommender.py      # توصيات الاستجابة
│   │   ├── playbook_selector.py         # اختيار دليل التشغيل
│   │   └── priority_ranker.py           # ترتيب الأولويات
│   ├── 📁 models/
│   │   ├── trained/                     # نماذج مدربة
│   │   ├── configs/
│   │   └── evaluation/
│   ├── 📁 ai-chat/
│   │   ├── chat_handler.py              # واجهة المحادثة
│   │   ├── context_builder.py           # بناء سياق المحادثة
│   │   └── knowledge_base.py            # قاعدة المعرفة
│   └── 📁 tests/
│
├── 📁 frontend/                         # E7: الواجهات
│   ├── 📁 soc-dashboard/
│   │   ├── 📁 src/
│   │   │   ├── 📁 components/
│   │   │   │   ├── AlertPanel.jsx
│   │   │   │   ├── CaseTimeline.jsx
│   │   │   │   ├── ForensicsView.jsx
│   │   │   │   ├── ThreatMap.jsx
│   │   │   │   ├── AttackNavigator.jsx
│   │   │   │   ├── AIAssistant.jsx      # NEW
│   │   │   │   ├── ApprovalQueue.jsx
│   │   │   │   └── MetricsDashboard.jsx
│   │   │   ├── 📁 pages/
│   │   │   │   ├── Dashboard.jsx
│   │   │   │   ├── Cases.jsx
│   │   │   │   ├── Forensics.jsx
│   │   │   │   ├── Intel.jsx
│   │   │   │   ├── Automation.jsx
│   │   │   │   ├── AIHub.jsx            # NEW
│   │   │   │   ├── Reports.jsx
│   │   │   │   └── Settings.jsx
│   │   │   ├── 📁 services/
│   │   │   │   └── api.js
│   │   │   └── App.jsx
│   │   ├── package.json
│   │   └── vite.config.js
│   └── 📁 report-templates/
│       ├── technical_report.html
│       ├── executive_report.html
│       └── forensics_report.html
│
├── 📁 testing/                          # جميع المهندسين
│   ├── 📁 scenarios/
│   │   ├── SC-01_suspicious_command.yml
│   │   ├── SC-02_persistence.yml
│   │   ├── SC-03_credential_theft.yml
│   │   ├── SC-04_lateral_movement.yml
│   │   ├── SC-05_c2_channel.yml
│   │   └── SC-06_defense_evasion.yml
│   ├── 📁 lab-environment/
│   │   ├── victim-windows/
│   │   ├── victim-linux/
│   │   └── attacker/
│   ├── 📁 metrics/
│   │   ├── measurement_framework.py
│   │   └── results/
│   └── 📁 integration-tests/
│
└── 📁 docs/                             # التوثيق
    ├── installation-guide.md
    ├── user-guide.md
    ├── api-reference.md
    ├── architecture.md
    ├── ai-module-guide.md               # NEW
    └── troubleshooting.md
```

---

## 4. توزيع الأدوار على المهندسين السبعة

### ملخص الأدوار والمسؤوليات

```mermaid
flowchart LR
    E1["🔧 E1: شهاب الدين<br/>البنية التحتية<br/>+ قيادة المشروع"]
    E2["🖥️ E2: نبراس<br/>نقاط النهاية<br/>+ الكشف"]
    E3["🌐 E3: محمد طاهر<br/>الشبكة<br/>+ السجلات"]
    E4["🔍 E4: زكريا<br/>التحري الجنائي<br/>الرقمي"]
    E5["⚡ E5: احمد<br/>الأتمتة<br/>+ سير العمل"]
    E6["🎯 E6: محمد شماخ<br/>استخبارات التهديد<br/>+ إدارة الحالات"]
    E7["🤖 E7: محمد عابد<br/>الذكاء الاصطناعي<br/>+ الواجهات"]

    E1 -->|يوفر الحاويات| E2
    E1 -->|يوفر الحاويات| E3
    E1 -->|يوفر الحاويات| E4
    E1 -->|يوفر الحاويات| E5
    E1 -->|يوفر الحاويات| E6
    E1 -->|يوفر الحاويات| E7

    E2 -->|تنبيهات| E5
    E3 -->|سجلات| E5
    E4 -->|عينات| E5
    E5 -->|توجيه| E6
    E6 -->|إثراء| E5
    E7 -->|تصنيف ذكي| E5
    E7 -->|توصيات| E6
```

---

## 5. الخطة الأسبوعية التفصيلية (16 أسبوع)

### المرحلة الأولى: التأسيس (الأسابيع 1-3)

---

#### 📅 الأسبوع 1: إعداد البيئة والبنية الأساسية

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | إعداد Docker Compose الأساسي + تعريف الشبكات 7 + مستودع Git | `docker-compose.yml` + `networks.yml` يعمل | لا شيء |
| **E1** | تشغيل Portainer + OpenSearch + PostgreSQL | حاويات تعمل وتتصل | لا شيء |
| **E2** | دراسة Wazuh API + إعداد بيئة التطوير المحلية | وثيقة API endpoints + بيئة محلية جاهزة | لا شيء |
| **E3** | دراسة Suricata EVE JSON + Arkime API | وثيقة تنسيقات البيانات | لا شيء |
| **E4** | تصميم نموذج البيانات الجنائي (العينة الأم/الفرعية/الحيازة) | `schema.sql` مسودة أولى | لا شيء |
| **E5** | تصميم خوارزمية التوجيه (pseudocode) + نموذج البيانات الموحد | وثيقة تصميم محرك التوجيه | E4 (التنسيق على schema) |
| **E6** | دراسة MISP API + TheHive API + Cortex API | وثيقة APIs + data formats | لا شيء |
| **E7** | بحث وتقييم نماذج AI المناسبة + إعداد بيئة ML | تقرير تقييم النماذج + Jupyter setup | لا شيء |

---

#### 📅 الأسبوع 2: نموذج البيانات والتشغيل الأولي

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | نشر حاويات Wazuh Manager + Suricata + Velociraptor | جميع الحاويات الأساسية تعمل | أسبوع 1: E1 |
| **E1** | إعداد الشهادات TLS + متغيرات البيئة | `certs/` + `.env.example` | أسبوع 1: E1 |
| **E2** | تشغيل Wazuh Agent على جهاز اختبار + التحقق من الاتصال | Agent يرسل سجلات إلى Manager | أسبوع 2: E1 (حاويات) |
| **E3** | تشغيل Suricata على واجهة شبكة الاختبار | Suricata ينتج EVE logs | أسبوع 2: E1 (حاويات) |
| **E4** | إنهاء schema.sql + إنشاء ORM models | قاعدة بيانات جاهزة | أسبوع 1: E4, E5 |
| **E5** | بناء FastAPI skeleton + API Gateway + المسارات الأساسية | `/api/v1/cases`, `/api/v1/artifacts` | أسبوع 2: E4 (models) |
| **E6** | نشر MISP + TheHive + Cortex كحاويات | 3 حاويات تعمل وتتواصل | أسبوع 1: E1 |
| **E7** | تصميم معمارية وحدة الذكاء الاصطناعي + إعداد Dockerfile | تصميم معماري + Dockerfile يبني بنجاح | أسبوع 1: E7 |

---

#### 📅 الأسبوع 3: الموصلات الأولى والتكامل البدائي

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | نشر Shuffle + n8n + Caldera + CyberChef + EveBox | جميع الـ 15+ حاوية تعمل | أسبوع 2: E1 |
| **E1** | كتابة `healthcheck.sh` لجميع الخدمات | فحص صحة آلي | أسبوع 3: E1 |
| **E2** | بناء `wazuh-connector` (قراءة التنبيهات + تطبيع) | موصل يقرأ من Wazuh API ويحول للنموذج الموحد | أسبوع 2: E2, E5 |
| **E3** | بناء `suricata-connector` (قراءة EVE JSON + تطبيع) | موصل يقرأ Suricata alerts | أسبوع 2: E3, E5 |
| **E4** | بناء `evidence-collector` الهيكل + خوارزمية volatility_order | جمع أدلة مرتب بالتطاير (مرحلة 1-3) | أسبوع 2: E4 |
| **E5** | بناء `routing-engine` الأساسي + قواعد التوجيه الأولى | محرك يوجه 3 أنواع عينات | أسبوع 2: E5 |
| **E6** | بناء `misp-connector` (مزامنة IOCs) | موصل يقرأ ويكتب إلى MISP | أسبوع 2: E6 |
| **E7** | بناء `alert_classifier.py` (نموذج تصنيف أولي) | مصنف يميز 5 أنواع تنبيهات | أسبوع 2: E7 |

---

### المرحلة الثانية: بناء الوحدات الأساسية (الأسابيع 4-7)

---

#### 📅 الأسبوع 4: موصلات نقاط النهاية والشبكة

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | تحسين أداء الحاويات + إعداد volumes مستمرة | أداء محسن + بيانات مستمرة | أسبوع 3: E1 |
| **E2** | بناء `velociraptor-connector` + VQL queries للتحري | موصل Velociraptor كامل | أسبوع 3: E2 |
| **E2** | بناء `fleet-connector` + osquery packs | موصل FleetDM كامل | أسبوع 3: E2 |
| **E3** | بناء `arkime-connector` + تكامل PCAP | موصل Arkime كامل | أسبوع 3: E3 |
| **E3** | بناء `log-pipeline` (OpenSearch indexer + templates) | خط أنابيب السجلات كامل | أسبوع 3: E3 |
| **E4** | إكمال evidence-collector (المراحل 4-10) | جمع أدلة كامل (10 مراحل) | أسبوع 3: E4 |
| **E5** | بناء `incident-workflow` (المراحل 1-5: الاستقبال والإثراء) | سير عمل آلي للمراحل التلقائية | أسبوع 3: E5 |
| **E6** | بناء `thehive-connector` (إنشاء حالات + observables) | موصل TheHive كامل | أسبوع 3: E6 |
| **E7** | بناء `severity_predictor.py` + `false_positive_detector.py` | نموذجان يعملان على بيانات تدريب | أسبوع 3: E7 |

---

#### 📅 الأسبوع 5: محور التحري الجنائي والتكامل

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | إعداد بيئة الاختبار المعزولة (victim VMs) | أجهزة Windows + Linux اختبارية | أسبوع 4: E1 |
| **E2** | كتابة قواعد الكشف (Sigma + YARA) للسيناريوهات 1-3 | 15+ قاعدة كشف مصنفة بـ ATT&CK | أسبوع 4: E2 |
| **E3** | بناء `evebox-connector` + تكامل Suricata alerts | عرض تنبيهات الشبكة موحد | أسبوع 4: E3 |
| **E4** | بناء `sub-artifact-extractor` + `parent_linker` | استخراج عينات فرعية وربطها بالأم | أسبوع 4: E4 |
| **E4** | بناء `chain-of-custody` (SHA-256 + provenance) | سلسلة حيازة كاملة 100% | أسبوع 4: E4 |
| **E5** | توسيع محرك التوجيه (6+ أنواع + fallback) | توجيه دقيق ≥ 90% | أسبوع 4: E5 |
| **E6** | بناء `cortex-connector` (Analyzers + Responders) | تشغيل محللات Cortex من المنصة | أسبوع 4: E6 |
| **E7** | بناء `anomaly_scorer.py` + `baseline_builder.py` | كشف شذوذ أولي يعمل | أسبوع 4: E7 |

---

#### 📅 الأسبوع 6: الأتمتة وسير العمل

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | إعداد النسخ الاحتياطي + سكربتات الاسترداد | `backup.sh` + `restore.sh` | أسبوع 5: E1 |
| **E2** | كتابة قواعد الكشف للسيناريوهات 4-6 | 15+ قاعدة إضافية | أسبوع 5: E2 |
| **E3** | بناء `timestamp_normalizer.py` (توحيد UTC) | جميع الأحداث بتوقيت موحد | أسبوع 5: E3 |
| **E4** | بناء `cyberchef-connector` + recipe templates | تحليل تلقائي عبر CyberChef | أسبوع 5: E4 |
| **E4** | بناء `forensics-hub` controller كامل | التحكم بجلسات التحري | أسبوع 5: E4 |
| **E5** | بناء `shuffle-connector` + 4 playbooks | Playbooks: عزل + حظر + تعطيل + إثراء | أسبوع 5: E5 |
| **E5** | بناء `approval-system` (HITL) | نظام اعتماد بشري كامل | أسبوع 5: E5 |
| **E6** | بناء `enrichment-pipeline` | إثراء آلي للمؤشرات | أسبوع 5: E6 |
| **E7** | بناء `report_summarizer.py` + `incident_narrator.py` | تلخيص وسرد آلي بالذكاء الاصطناعي | أسبوع 5: E7 |

---

#### 📅 الأسبوع 7: إكمال محرك سير العمل

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | مراجعة أمنية لجميع الحاويات + hardening | تقرير أمني + إصلاحات | أسبوع 6: E1 |
| **E2** | تكامل قواعد الكشف مع Wazuh rules | قواعد مفعلة وتعمل | أسبوع 6: E2 |
| **E3** | تكامل السجلات مع OpenSearch dashboards | لوحات بحث جاهزة | أسبوع 6: E3 |
| **E4** | بناء `consent_checker.py` (خوارزمية فحص الموافقة) | فحص موافقة كامل قبل أي تحري | أسبوع 6: E4 |
| **E5** | إكمال `incident-workflow` (المراحل 6-13) | سير عمل 13 خطوة كامل | أسبوع 6: E5 |
| **E5** | بناء `n8n-connector` + workflows التقارير | 3 workflows: يومي + أسبوعي + تصعيد | أسبوع 6: E5 |
| **E6** | بناء `caldera-connector` + adversary profiles | تشغيل محاكاة من المنصة | أسبوع 6: E6 |
| **E7** | بناء `response_recommender.py` + `playbook_selector.py` | توصيات استجابة ذكية | أسبوع 6: E7 |

---

### المرحلة الثالثة: التكامل والواجهات (الأسابيع 8-11)

---

#### 📅 الأسبوع 8: تكامل بين الوحدات

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | تكامل الشبكات بين جميع الحاويات | تواصل كامل بين 15+ خدمة | أسابيع 1-7: E1 |
| **E2** | تكامل endpoint-module → routing-engine | تنبيهات نقاط النهاية تصل لمحرك التوجيه | أسبوع 7: E2, E5 |
| **E3** | تكامل network-module → routing-engine | تنبيهات الشبكة تصل لمحرك التوجيه | أسبوع 7: E3, E5 |
| **E4** | تكامل forensics-module → routing-engine | عينات التحري توجه تلقائياً | أسبوع 7: E4, E5 |
| **E5** | تكامل routing-engine → كل الوحدات | سير عمل كامل من الكشف للتقرير | أسبوع 7: E2, E3, E4, E5 |
| **E6** | تكامل intel-module → enrichment → TheHive | إثراء وإنشاء حالات آلي | أسبوع 7: E6, E5 |
| **E7** | تكامل AI-module → routing-engine + dashboard | تصنيف ذكي يعمل ضمن سير العمل | أسبوع 7: E7, E5 |

---

#### 📅 الأسبوع 9: الواجهة الرئيسية (SOC Dashboard)

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | إعداد Nginx reverse proxy + SSL للواجهة | واجهة آمنة على HTTPS | أسبوع 8: E1 |
| **E2** | API لبيانات نقاط النهاية للواجهة | endpoints بيانات الأجهزة والتنبيهات | أسبوع 8: E2 |
| **E3** | API لبيانات الشبكة والسجلات للواجهة | endpoints بيانات الشبكة | أسبوع 8: E3 |
| **E4** | API لبيانات التحري الجنائي للواجهة | endpoints بيانات الأدلة والعينات | أسبوع 8: E4 |
| **E5** | API لبيانات سير العمل والاعتمادات | endpoints الأتمتة | أسبوع 8: E5 |
| **E6** | API لبيانات الاستخبارات والتغطية | endpoints الاستخبارات | أسبوع 8: E6 |
| **E7** | بناء SOC Dashboard (React): Dashboard + Cases + Alerts | 3 صفحات رئيسية تعمل | أسبوع 8: الجميع |

---

#### 📅 الأسبوع 10: إكمال الواجهة + تقارير

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | تحسين أداء Docker (memory limits, restart policies) | تشغيل مستقر تحت الحمل | أسبوع 9: E1 |
| **E2** | صفحة Endpoint Monitoring في الواجهة (بيانات) | عرض حالة الأجهزة | أسبوع 9: E7 |
| **E3** | صفحة Network Monitoring في الواجهة (بيانات) | عرض تنبيهات الشبكة | أسبوع 9: E7 |
| **E4** | صفحة Forensics في الواجهة (بيانات) | عرض الأدلة والجلسات | أسبوع 9: E7 |
| **E5** | بناء قوالب التقارير (فني + تنفيذي + جنائي) | 3 قوالب HTML | أسبوع 9: E5 |
| **E6** | صفحة ATT&CK Navigator + Coverage Map | خريطة تغطية تفاعلية | أسبوع 9: E7 |
| **E7** | بناء AIAssistant component + صفحة AI Hub | واجهة محادثة AI + لوحة تحكم | أسبوع 9: E7 |
| **E7** | بناء `ai-chat` (chat_handler + context_builder) | محادثة ذكية تعمل | أسبوع 9: E7 |

---

#### 📅 الأسبوع 11: صقل التكامل واختبارات الوحدة

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | كتابة `deploy.sh` (نشر بأمر واحد) | تشغيل المنظومة كاملة بأمر واحد | أسبوع 10: E1 |
| **E2** | اختبارات وحدة لـ endpoint-module | ≥ 80% تغطية | أسبوع 10: E2 |
| **E3** | اختبارات وحدة لـ network-module | ≥ 80% تغطية | أسبوع 10: E3 |
| **E4** | اختبارات وحدة لـ forensics-module | ≥ 80% تغطية | أسبوع 10: E4 |
| **E5** | اختبارات وحدة لـ automation-module | ≥ 80% تغطية | أسبوع 10: E5 |
| **E6** | اختبارات وحدة لـ intel-module | ≥ 80% تغطية | أسبوع 10: E6 |
| **E7** | اختبارات وحدة لـ ai-module + تقييم النماذج | دقة ≥ 85% + تغطية ≥ 80% | أسبوع 10: E7 |

---

### المرحلة الرابعة: الاختبار والتقييم (الأسابيع 12-14)

---

#### 📅 الأسبوع 12: تنفيذ السيناريوهات 1-3

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | تهيئة بيئة الاختبار المعزولة الكاملة | مختبر جاهز ومعزول | أسبوع 11: E1 |
| **E2** | تنفيذ SC-01 (أمر مشبوه) + قياس | نتائج MTTD, MTTR | أسبوع 11: الجميع |
| **E3** | تنفيذ SC-02 (تثبيت خدمة) + قياس | نتائج MTTD, MTTR | أسبوع 11: الجميع |
| **E4** | تنفيذ SC-03 (سرقة اعتمادات) + قياس + تحري جنائي | نتائج + سلسلة حيازة كاملة | أسبوع 11: الجميع |
| **E5** | تشغيل سير العمل الكامل للسيناريوهات 1-3 | سير عمل 13 خطوة مكتمل | أسبوع 11: الجميع |
| **E6** | قياس تغطية ATT&CK للسيناريوهات 1-3 | خريطة تغطية محدثة | أسبوع 11: الجميع |
| **E7** | قياس أداء AI (دقة التصنيف + كشف الإنذارات الكاذبة) | تقرير أداء AI | أسبوع 11: الجميع |

---

#### 📅 الأسبوع 13: تنفيذ السيناريوهات 4-6

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | مراقبة استقرار البنية التحتية أثناء الاختبار | تقرير استقرار | أسبوع 12: E1 |
| **E2** | تنفيذ SC-04 (حركة جانبية) + قياس | نتائج MTTD, MTTR, MTTC | أسبوع 12 |
| **E3** | تنفيذ SC-05 (قناة C2) + قياس | نتائج كشف الشبكة | أسبوع 12 |
| **E4** | تنفيذ SC-06 (تعطيل حماية) + قياس + تحري جنائي | نتائج + أدلة كاملة | أسبوع 12 |
| **E5** | تشغيل سير العمل الكامل للسيناريوهات 4-6 + قياس أتمتة | نسبة أتمتة ≥ 60% | أسبوع 12 |
| **E6** | قياس تغطية ATT&CK الكاملة + تحسين القواعد | تغطية ≥ 81% | أسبوع 12 |
| **E7** | تقييم شامل لوحدة AI + تحسين النماذج | دقة ≥ 85% + تقرير شامل | أسبوع 12 |

---

#### 📅 الأسبوع 14: تحليل النتائج وإصلاح العيوب

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | إصلاح أي مشاكل بنية تحتية ظهرت | بنية مستقرة نهائية | أسبوع 13 |
| **E2** | تحسين قواعد الكشف بناءً على النتائج | قواعد محسنة | أسبوع 13 |
| **E3** | تحسين خط أنابيب السجلات بناءً على النتائج | أداء محسن | أسبوع 13 |
| **E4** | التحقق من اكتمال سلسلة الحيازة 100% | تقرير حيازة نهائي | أسبوع 13 |
| **E5** | تحسين سير العمل + إصلاح bottlenecks | أداء محسن | أسبوع 13 |
| **E6** | تحسين التغطية → ≥ 89% | قواعد إضافية | أسبوع 13 |
| **E7** | تحسين نماذج AI بناءً على بيانات حقيقية من الاختبارات | نماذج أكثر دقة | أسبوع 13 |
| **الجميع** | تجميع جدول النتائج الكمية | جدول مقارنة يدوي vs آلي | أسبوع 13 |

---

### المرحلة الخامسة: التوثيق والتسليم (الأسابيع 15-16)

---

#### 📅 الأسبوع 15: التوثيق

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | كتابة `installation-guide.md` + `troubleshooting.md` | دليل تثبيت كامل | أسبوع 14 |
| **E2** | توثيق endpoint-module + قواعد الكشف | وثائق API + قواعد | أسبوع 14 |
| **E3** | توثيق network-module + خط السجلات | وثائق API | أسبوع 14 |
| **E4** | توثيق forensics-module + خوارزميات الجمع | وثائق شاملة | أسبوع 14 |
| **E5** | توثيق automation-module + سير العمل + API reference | وثائق شاملة | أسبوع 14 |
| **E6** | توثيق intel-module + تغطية ATT&CK | وثائق شاملة | أسبوع 14 |
| **E7** | كتابة `ai-module-guide.md` + `user-guide.md` | دليل AI + دليل مستخدم | أسبوع 14 |

---

#### 📅 الأسبوع 16: المراجعة النهائية والتسليم

| المهندس | المهمة | المخرج | التبعيات |
|---------|--------|--------|----------|
| **E1** | اختبار تشغيل كامل من الصفر + تنظيف المستودع | تشغيل بأمر واحد يعمل | أسبوع 15 |
| **E2** | مراجعة نظير لوحدة E3 + إصلاحات | تقرير مراجعة | أسبوع 15 |
| **E3** | مراجعة نظير لوحدة E2 + إصلاحات | تقرير مراجعة | أسبوع 15 |
| **E4** | مراجعة نظير لوحدة E5 + إصلاحات | تقرير مراجعة | أسبوع 15 |
| **E5** | مراجعة نظير لوحدة E4 + إصلاحات | تقرير مراجعة | أسبوع 15 |
| **E6** | مراجعة نظير لوحدة E7 + إصلاحات | تقرير مراجعة | أسبوع 15 |
| **E7** | مراجعة نظير لوحدة E6 + إصلاحات + تسجيل عرض | تقرير مراجعة + عرض | أسبوع 15 |
| **الجميع** | إعداد العرض التقديمي النهائي | عرض جاهز للمناقشة | أسبوع 15 |

---

## 6. وصف المهام التفصيلي لكل مهندس

### 🔧 E1: شهاب الدين — قائد المشروع + البنية التحتية

**المسؤولية الكاملة:**
- **قيادة المشروع:** إدارة Git (branching strategy: `main` → `develop` → `feature/<module>`)، مراجعة Pull Requests، حل النزاعات
- **Docker Compose:** تعريف جميع الخدمات (15+ حاوية) مع الشبكات والـ volumes
- **الأمان:** إنشاء شهادات TLS، إدارة الأسرار عبر `.env`، عدم تخزين أسرار في المستودع
- **الشبكات:** تصميم وتنفيذ 7 شبكات Docker معزولة
- **النشر:** كتابة سكربتات النشر والفحص الصحي والنسخ الاحتياطي
- **Portainer:** إعداده لإدارة مرئية للحاويات

**الملفات المملوكة:**
```
infrastructure/*, docker-compose.yml, .env.example, Makefile
```

**المعرفة المطلوبة:**
Docker, Docker Compose, Linux networking, TLS/SSL, Bash scripting, Git administration

---

### 🖥️ E2: نبراس — محور نقاط النهاية والكشف

**المسؤولية الكاملة:**
- **موصلات نقاط النهاية:** بناء 3 موصلات (Wazuh, Velociraptor, FleetDM) تقرأ من APIs وتحول للنموذج الموحد
- **قواعد الكشف:** كتابة 30+ قاعدة Sigma + YARA تغطي السيناريوهات الستة، مصنفة بمعرفات MITRE ATT&CK
- **تطبيع التنبيهات:** تحويل تنسيقات مختلفة إلى نموذج موحد مع حقول: `timestamp_utc`, `source`, `severity`, `technique_id`, `description`
- **VQL Queries:** كتابة استعلامات Velociraptor لجمع الأدلة

**الملفات المملوكة:**
```
endpoint-module/*
```

**الواجهة مع الآخرين:**
- يرسل التنبيهات المطبعة إلى → **E5** (محرك التوجيه)
- يستقبل طلبات جمع أدلة من → **E4** (التحري)
- يوفر بيانات لـ → **E7** (الواجهة)

**مثال على قاعدة كشف Sigma:**
```yaml
title: Suspicious PowerShell Execution
id: rule-001
status: stable
level: high
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith: '\powershell.exe'
    CommandLine|contains:
      - '-enc'
      - '-EncodedCommand'
      - 'IEX'
      - 'Invoke-Expression'
  condition: selection
tags:
  - attack.execution
  - attack.t1059.001
```

---

### 🌐 E3: محمد طاهر — محور الشبكة والسجلات

**المسؤولية الكاملة:**
- **Suricata Connector:** قراءة EVE JSON، تطبيع التنبيهات، ربطها بمعرفات ATT&CK
- **Arkime Connector:** تكامل مع واجهة PCAP، البحث في جلسات الشبكة
- **EveBox Connector:** عرض وإدارة تنبيهات Suricata
- **خط أنابيب السجلات:** بناء pipeline كامل: تجميع → تطبيع → فهرسة في OpenSearch
- **تطبيع الزمن:** تحويل جميع الطوابع الزمنية إلى UTC
- **قوالب الفهرسة:** إعداد index templates لـ OpenSearch

**الملفات المملوكة:**
```
network-module/*
```

**الواجهة مع الآخرين:**
- يرسل التنبيهات والسجلات المطبعة إلى → **E5** (محرك التوجيه)
- يوفر بيانات PCAP لـ → **E4** (التحري الجنائي)
- يوفر بيانات لـ → **E7** (الواجهة)

**مثال على تطبيع الزمن:**
```python
from datetime import datetime, timezone

def normalize_timestamp(raw: str, source_format: str) -> str:
    """Convert any timestamp to ISO 8601 UTC."""
    dt = datetime.strptime(raw, source_format)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()
```

---

### 🔍 E4: زكريا — محور التحري الجنائي الرقمي

**المسؤولية الكاملة:**
- **محور التحري (Forensics Hub):** بناء المتحكم الرئيسي الذي يدير جلسات التحري من البداية للنهاية
- **جمع الأدلة (10 مراحل):** تنفيذ خوارزمية جمع الأدلة حسب درجة التطاير:
  1. محتوى الذاكرة الحية
  2. العمليات قيد التشغيل وشجرتها
  3. الاتصالات الشبكية النشطة
  4. الجلسات والمستخدمون المتصلون
  5. المهام المجدولة
  6. مفاتيح التسجيل الحساسة
  7. سجلات الأحداث
  8. الملفات المؤقتة والمشبوهة
  9. برامج التثبيت والخدمات
  10. البيانات الوصفية للنظام
- **استخراج العينات الفرعية:** تفكيك الدليل الخام إلى عينات فرعية مصنفة (ملف، عملية، اتصال، سجل، مفتاح)
- **سلسلة الحيازة:** حفظ SHA-256 + المصدر + الزمن + الفاعل لكل انتقال
- **خوارزمية فحص الموافقة:** التحقق من الموافقة المستنيرة قبل أي فحص

**الملفات المملوكة:**
```
forensics-module/*
```

**مثال على خوارزمية فحص الموافقة:**
```python
def check_consent(case_id: str, host_id: str, purpose: str) -> ConsentRecord:
    """Validate informed consent before forensic examination."""
    record = db.query(Consent).filter(
        Consent.case_id == case_id,
        Consent.state == 'active',
        Consent.purpose == purpose,
        Consent.scope_hosts.contains(host_id),
        Consent.valid_from <= datetime.utcnow(),
        Consent.valid_to >= datetime.utcnow()
    ).first()

    if not record:
        audit_log.record('consent.denied', case_id=case_id, host=host_id)
        raise ConsentError(f"No valid consent for host {host_id}")

    audit_log.record('consent.verified', case_id=case_id, consent_id=record.id)
    return record
```

---

### ⚡ E5: احمد — الأتمتة وسير العمل

**المسؤولية الكاملة:**
- **محرك التوجيه (Routing Engine):** تنفيذ خوارزمية `evaluate(artifact, rules)`:
  1. استقبال العينة مع خصائصها (النوع، الامتداد، المصدر، الخطورة)
  2. مطابقة الشروط مع القواعد المخزنة
  3. ترتيب تصاعدي بالأولوية
  4. حساب التحديد (Specificity) عند تساوي الأولوية
  5. تنفيذ التوجيه أو Fallback إلى `case_mgmt`
- **سير عمل الحادثة (13 خطوة):** تنفيذ الخوارزمية الكاملة
- **Shuffle Connector:** بناء 4 playbooks (عزل جهاز، حظر IP، تعطيل حساب، إثراء IOC)
- **n8n Connector:** بناء 3 workflows (تقرير يومي، ملخص أسبوعي، تصعيد تنبيه)
- **نظام الاعتماد (HITL):** إجراءات حساسة تحتاج موافقة بشرية مع timeout
- **نموذج البيانات المشترك:** المساهمة في تصميم schema.sql مع E4

**الملفات المملوكة:**
```
automation-module/*, platform-core/api-gateway/*, platform-core/data-model/*
```

**مثال على خوارزمية التوجيه:**
```python
def evaluate(artifact: Artifact, rules: List[Rule]) -> RoutingDecision:
    """Route artifact to the appropriate analysis hub."""
    matched = []
    for rule in rules:
        if not rule.enabled:
            continue
        if rule.match_kind and rule.match_kind != artifact.kind:
            continue
        if rule.match_extension and rule.match_extension != artifact.extension:
            continue
        if rule.match_source and rule.match_source != artifact.source:
            continue
        if rule.match_severity and rule.match_severity != artifact.severity:
            continue

        specificity = sum([
            bool(rule.match_extension),
            bool(rule.match_source),
            bool(rule.match_severity)
        ])
        matched.append((rule.priority, -specificity, rule))

    if not matched:
        return RoutingDecision(
            target='case_mgmt',
            reason='no_matching_rule (fallback)',
            rule_id=None
        )

    matched.sort(key=lambda x: (x[0], x[1]))
    best = matched[0][2]
    return RoutingDecision(
        target=best.target_hub,
        reason=best.description,
        rule_id=best.id
    )
```

---

### 🎯 E6: محمد شماخ — استخبارات التهديد وإدارة الحالات

**المسؤولية الكاملة:**
- **MISP Connector:** مزامنة IOCs ثنائية الاتجاه (استيراد + تصدير)، إدارة feeds
- **TheHive Connector:** إنشاء حالات + إدارة observables + alerts
- **Cortex Connector:** تشغيل Analyzers (VirusTotal, OTX, MISP lookup) + Responders
- **خط أنابيب الإثراء:** إثراء آلي للمؤشرات (IP, Hash, Domain) بسمعة وخطورة
- **Caldera Connector:** تشغيل محاكاة خصوم من المنصة
- **ATT&CK Navigator:** بناء خرائط تغطية تلقائية

**الملفات المملوكة:**
```
intel-module/*
```

**مثال على خط أنابيب الإثراء:**
```python
async def enrich_observable(observable: Observable) -> EnrichmentResult:
    """Enrich an IOC through multiple intelligence sources."""
    results = await asyncio.gather(
        misp_lookup(observable.value),
        cortex_analyze(observable.value, observable.type),
        check_reputation(observable.value)
    )

    combined = EnrichmentResult(
        observable_id=observable.id,
        reputation=aggregate_reputation(results),
        tags=merge_tags(results),
        related_events=collect_related(results),
        enriched_at=datetime.utcnow()
    )
    return combined
```

---

### 🤖 E7: محمد عابد — الذكاء الاصطناعي والواجهات

**المسؤولية الكاملة:**

#### أ. وحدة الذكاء الاصطناعي (ai-module):
- **تصنيف التنبيهات:** نموذج ML يصنف التنبيهات إلى 5+ فئات (malware, intrusion, policy violation, reconnaissance, data exfiltration)
- **تقدير الخطورة:** نموذج يتنبأ بمستوى الخطورة (low/medium/high/critical) بناءً على السياق
- **كشف الإنذارات الكاذبة:** نموذج يقلل False Positives من ~34% إلى ~10%
- **كشف الشذوذ:** بناء خط أساس + تسجيل انحرافات
- **تلخيص التقارير:** تلخيص آلي بالذكاء الاصطناعي باللغتين العربية والإنجليزية
- **سرد الحادثة:** وصف تقني بلغة طبيعية
- **توصيات الاستجابة:** اقتراح playbooks بناءً على نوع التهديد
- **مساعد المحادثة (AI Chat):** واجهة محادثة للمحلل للاستفسار عن الحوادث

#### ب. الواجهة الأمامية (frontend):
- **SOC Dashboard:** لوحة تحكم رئيسية تعرض: التنبيهات، الحالات، الأجهزة، المؤشرات
- **Case Timeline:** خط زمني تفاعلي للحادثة
- **Forensics View:** عرض الأدلة والعينات الفرعية
- **AI Hub:** صفحة الذكاء الاصطناعي (تصنيفات، توصيات، محادثة)
- **Approval Queue:** قائمة الاعتمادات المعلقة
- **ATT&CK Navigator:** خريطة تغطية تفاعلية
- **Reports:** إنشاء وتصدير التقارير

**الملفات المملوكة:**
```
ai-module/*, frontend/*
```

**مثال على مصنف التنبيهات:**
```python
class AlertClassifier:
    """AI-powered alert classification using pre-trained model."""

    def __init__(self, model_path: str):
        self.model = load_model(model_path)
        self.categories = [
            'malware', 'intrusion', 'policy_violation',
            'reconnaissance', 'data_exfiltration', 'lateral_movement'
        ]

    def classify(self, alert: NormalizedAlert) -> ClassificationResult:
        features = self._extract_features(alert)
        probabilities = self.model.predict_proba(features)
        top_category = self.categories[probabilities.argmax()]

        return ClassificationResult(
            category=top_category,
            confidence=float(probabilities.max()),
            all_scores=dict(zip(self.categories, probabilities.tolist())),
            explanation=self._generate_explanation(alert, top_category)
        )
```

---

## 7. مصفوفة التبعيات ومنع التضارب

### 7.1 خريطة التبعيات بين الوحدات

```mermaid
flowchart TD
    INF["infrastructure/<br/>E1"]
    PC["platform-core/<br/>E1+E5"]
    EP["endpoint-module/<br/>E2"]
    NM["network-module/<br/>E3"]
    FM["forensics-module/<br/>E4"]
    AM["automation-module/<br/>E5"]
    IM["intel-module/<br/>E6"]
    AIM["ai-module/<br/>E7"]
    FE["frontend/<br/>E7"]

    INF -->|حاويات| EP
    INF -->|حاويات| NM
    INF -->|حاويات| FM
    INF -->|حاويات| AM
    INF -->|حاويات| IM
    INF -->|حاويات| AIM

    PC -->|data models + API| EP
    PC -->|data models + API| NM
    PC -->|data models + API| FM
    PC -->|data models + API| AM
    PC -->|data models + API| IM
    PC -->|data models + API| AIM

    EP -->|normalized alerts| AM
    NM -->|normalized logs| AM
    FM -->|artifacts| AM
    IM -->|enrichment| AM
    AIM -->|classifications| AM

    AM -->|cases| IM
    AM -->|routing decisions| FM

    EP -->|API data| FE
    NM -->|API data| FE
    FM -->|API data| FE
    AM -->|API data| FE
    IM -->|API data| FE
    AIM -->|API data| FE
```

### 7.2 قواعد منع التضارب

> [!CAUTION]
> **قواعد ملزمة لمنع التضارب:**

| القاعدة | الوصف |
|---------|-------|
| **ملكية الملفات** | كل مجلد module له مالك واحد فقط. لا يعدل أحد ملفات مجلد غيره مباشرة |
| **الواجهات المشتركة** | التواصل بين الوحدات يكون **فقط** عبر `platform-core/api-gateway/` |
| **النموذج الموحد** | جميع البيانات المتبادلة تستخدم schemas من `platform-core/schemas/` |
| **Git Branching** | كل مهندس يعمل على `feature/<module>-<task>` ويرسل PR إلى `develop` |
| **Code Review** | كل PR يحتاج مراجعة من E1 + مهندس آخر على الأقل |
| **لا تعديل مباشر** | ممنوع الدفع مباشرة إلى `main` أو `develop` |
| **الاجتماعات** | اجتماع يومي 15 دقيقة (standup) + اجتماع أسبوعي 60 دقيقة |

### 7.3 العقود بين الوحدات (Interface Contracts)

```python
# ===== العقد المشترك: NormalizedAlert =====
# يستخدمه: E2 (إنتاج), E3 (إنتاج), E5 (استهلاك), E7 (استهلاك)

class NormalizedAlert(BaseModel):
    alert_id: str           # UUID فريد
    timestamp_utc: str      # ISO 8601 UTC
    source: str             # 'wazuh' | 'suricata' | 'velociraptor' | ...
    source_raw_id: str      # ID من المصدر الأصلي
    severity: str           # 'low' | 'medium' | 'high' | 'critical'
    technique_id: str       # MITRE ATT&CK ID e.g. 'T1059.001'
    tactic: str             # e.g. 'execution'
    title: str
    description: str
    host_id: str
    indicators: List[str]   # IOCs
    raw_data: dict          # البيانات الخام من المصدر

# ===== العقد المشترك: Artifact =====
# يستخدمه: E4 (إنتاج), E5 (توجيه), E6 (تحليل)

class Artifact(BaseModel):
    artifact_id: str
    parent_id: Optional[str]    # None للعينة الأم
    kind: str                   # 'file' | 'process' | 'connection' | 'log' | 'registry_key'
    extension: Optional[str]    # e.g. '.exe', '.evtx'
    source: str                 # 'memory_dump' | 'disk_image' | ...
    severity: str
    sha256: str
    provenance: dict            # {collected_by, collected_at, method}
    chain_of_custody: List[dict]

# ===== العقد المشترك: RoutingDecision =====
# يستخدمه: E5 (إنتاج), E4 (استهلاك), E6 (استهلاك)

class RoutingDecision(BaseModel):
    decision_id: str
    artifact_id: str
    target: str             # 'forensics_hub' | 'malware_analysis' | 'intel_enrichment' | 'case_mgmt'
    reason: str
    rule_id: Optional[str]
    decided_at: str         # ISO 8601 UTC
```

---

## 8. بروتوكولات التكامل بين الفرق

### 8.1 بروتوكول الاتصال بين الوحدات

```mermaid
sequenceDiagram
    participant E2 as E2: نقاط النهاية
    participant API as API Gateway (E5)
    participant RE as محرك التوجيه (E5)
    participant E6 as E6: الاستخبارات
    participant E4 as E4: التحري
    participant E7 as E7: الذكاء الاصطناعي
    participant TH as TheHive (E6)

    E2->>API: POST /api/v1/alerts (NormalizedAlert)
    API->>RE: توجيه التنبيه
    RE->>E7: POST /api/v1/ai/classify
    E7-->>RE: ClassificationResult
    RE->>E6: POST /api/v1/intel/enrich
    E6-->>RE: EnrichmentResult
    RE->>TH: POST /api/v1/cases (إنشاء حالة)
    RE->>E4: POST /api/v1/forensics/collect (إذا لزم)
    E4-->>RE: Artifacts[]
    RE->>E7: POST /api/v1/ai/recommend
    E7-->>RE: ResponseRecommendation
```

### 8.2 اجتماعات التنسيق

| النوع | التكرار | المدة | المشاركون | الهدف |
|-------|---------|-------|-----------|-------|
| **Daily Standup** | يومياً | 15 دقيقة | الجميع | ماذا أنجزت؟ ماذا سأعمل؟ هل يوجد عائق؟ |
| **Sprint Review** | أسبوعياً | 60 دقيقة | الجميع | عرض التقدم + تكامل |
| **تنسيق التكامل** | كل أسبوعين | 45 دقيقة | E1+E5 مع من يلزم | حل مشاكل التكامل |
| **مراجعة الكود** | عند كل PR | متغير | صاحب PR + مراجعان | جودة الكود |

---

## 9. معايير الجودة والقبول

### 9.1 معايير القبول الكمية

| المؤشر | القيمة المستهدفة | المسؤول الرئيسي |
|--------|------------------|-----------------|
| زمن الكشف (MTTD) | < 5 دقائق | E2, E3 |
| زمن الاستجابة (MTTR) | < 90 دقيقة | E5 |
| زمن الاحتواء (MTTC) | < 60 دقيقة | E5 |
| دقة توجيه العينات | ≥ 90% | E5 |
| اكتمال سلسلة الحيازة | 100% | E4 |
| نسبة الأتمتة | ≥ 60% | E5 |
| تغطية ATT&CK | ≥ 81% (هدف: 89%) | E2, E6 |
| دقة تصنيف AI | ≥ 85% | E7 |
| تقليل الإنذارات الكاذبة | من 34% إلى ≤ 10% | E7 |
| زمن إصدار التقرير | < 15 دقيقة | E5, E7 |
| تغطية اختبارات الوحدة | ≥ 80% | الجميع |
| صفر إجراء حساس بلا موافقة | 0 | E5 |

### 9.2 معايير الكود

| المعيار | التفصيل |
|---------|---------|
| **اللغات** | Python 3.11+ (Backend, AI), React + Vite (Frontend) |
| **التنسيق** | `black` + `isort` (Python), `prettier` (JS) |
| **الأنواع** | Type hints إلزامية في Python |
| **التوثيق** | Docstrings لكل دالة عامة |
| **الاختبارات** | pytest (Python), Jest (React) |
| **الأسرار** | لا أسرار في الكود أبداً → `.env` فقط |
| **الرسائل** | Conventional Commits: `feat:`, `fix:`, `docs:`, `test:` |

### 9.3 Stack التقنية الكاملة

| الطبقة | التقنية |
|--------|---------|
| الحاويات | Docker + Docker Compose |
| Backend API | FastAPI (Python 3.11+) |
| قاعدة البيانات | PostgreSQL (نموذج بيانات) + OpenSearch (سجلات) |
| ORM | SQLAlchemy |
| Frontend | React 18 + Vite + TailwindCSS |
| الذكاء الاصطناعي | scikit-learn + transformers (Hugging Face) + LangChain |
| الأتمتة | Shuffle SOAR + n8n |
| الرسائل | REST APIs + Webhooks |
| المراقبة | Portainer + healthcheck scripts |
| التوثيق | Markdown + Swagger/OpenAPI |

---

> [!TIP]
> **نصيحة للفريق:** ابدأوا بالتكامل مبكراً (من الأسبوع 3). لا تنتظروا حتى تكتمل جميع الوحدات. التكامل المبكر يكشف المشاكل قبل أن تتراكم. استخدموا mock data في البداية ثم استبدلوها ببيانات حقيقية.

---

> [!NOTE]
> **ملاحظة حول ميزة الذكاء الاصطناعي:** وحدة AI هي **إضافة جديدة** للمشروع تعمل كطبقة ذكية فوق سير العمل الأساسي. صُممت بحيث لا تكسر أي وظيفة أساسية — إذا تعطلت وحدة AI، تستمر المنصة بالعمل بالقواعد الثابتة. هذا يتبع مبدأ **graceful degradation**.
