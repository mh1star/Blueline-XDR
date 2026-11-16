# 🛡️ BlueLineXDR — الملكية والعقود والقواعد (المرجع المعتمد)

هذه الوثيقة هي **المرجع الوحيد** لتحديد من يملك ماذا. عند أي تعارض مع وثيقة أخرى، تُعتمد هذه الوثيقة. (وثيقة `PROJECT_STRUCTURE_AND_ENGINEERS_SCHEDULE.md` تحمل تنبيهاً يحيل إليها.)

## 1. الملكية (مالك واحد لكل مسار)

| المسار | المالك | ما يُسمح للآخرين |
|---|---|---|
| `docker-compose.yml`، `.env.example`، `Makefile`، `.gitignore` | E1 | عبر PR فقط |
| `infrastructure/` | E1 | عبر PR فقط |
| `platform-core/schemas/` (العقود المشتركة) | E5 (ويراجعها E1) | عبر PR فقط |
| `platform-core/data-model/schema.sql` | E1 (ويراجعه E4 و E5) | عبر PR فقط |
| `platform-core/auth/` (فحص الموافقة المستنيرة) | E4 | عبر PR فقط |
| `platform-core/api-gateway/main.py` و`routers/` | E5 | كل وحدة تضيف **ملف router خاص بها** عبر PR |
| `endpoint-module/` | E2 | عبر PR فقط |
| `network-module/` | E3 | عبر PR فقط |
| `forensics-module/` | E4 | عبر PR فقط |
| `automation-module/` | E5 | عبر PR فقط |
| `intel-module/` | E6 | عبر PR فقط |
| `ai-module/` و`frontend/` | E7 | عبر PR فقط |
| `testing/` (السيناريوهات والقياسات) | E1 (ينفذها الجميع) | عبر PR فقط |

**ملفات الـ routers** (لكل ملف مالك واحد):
- `routers/alerts.py`، `cases.py`، `artifacts.py`، `approvals.py`: E5
- `routers/endpoints.py`: E2 (يُنشأ في الأسبوع 9)
- `routers/network.py`: E3 (الأسبوع 9)
- `routers/forensics.py`: E4 (الأسبوع 9)
- `routers/intel.py`: E6 (الأسبوع 9)
- `routers/ai.py`: E7 (الأسبوع 8)

الـ `main.py` الحالي ينفذ: `/health`، `/api/v1/alerts`، `/api/v1/cases`، `/api/v1/artifacts`، `/api/v1/approvals/*`، `/api/v1/ai/classify`. بقية الـ routers يضيفها أصحابها في أسابيعهم.

## 2. العقود (تعريف واحد لكل عقد)

كل العقود موجودة في `platform-core/schemas/contracts.py`. لا توجد وحدة تعرّف نسخة خاصة بها.

| العقد | المنتج | المستهلكون |
|---|---|---|
| `NormalizedAlert` | موصلات E2 و E3 | سير العمل (E5)، E6، E7 |
| `Artifact` | E4 | توجيه E5، E6، E7 |
| `RoutingDecision` | E5 | E4، E6 |

القيم المسموحة فقط:
- `Severity`: `low`، `medium`، `high`، `critical`. Suricata بالقيم 1/2/3 يُحوَّل إلى high/medium/low.
- `ArtifactKind`: `file`، `process`، `connection`، `log`، `registry_key`، `event_log`
- `RoutingTarget`: `forensics_hub`، `malware_analysis`، `intel_enrichment`، `misp`، `cortex`، `cyberchef`، `velociraptor`، `case_mgmt`

القواعد:
- الطوابع الزمنية بصيغة UTC ISO-8601.
- `sha256` بطول 64 حرفاً سداسياً عشرياً.
- قاعدة توجيه بهدف غير معروف تُرفض عند إنشائها.

## 3. الإجراءات الحساسة والموافقة (غير قابلة للتفاوض)

- الإجراءات الحساسة: `ISOLATE_HOST`، `TERMINATE_PROCESS`، `BLOCK_IP`، `DISABLE_ACCOUNT`، `DELETE_FILE`.
- لا ينفذ الإجراء الحساس إلا إذا كانت حالته `APPROVED` وغير منتهية الصلاحية، وينفذ **مرة واحدة** فقط (`EXECUTED`).
- جمع الأدلة الجنائية يتطلب نجاح فحص الموافقة المستنيرة (`ConsentValidator`)، وهو تطبيق واحد فقط.
- جداول سجل التدقيق وسلسلة الحيازة تقبل الإلحاق فقط (trigger في `schema.sql`).
- أي وحدة تبلغ "غير متصل" عند غياب الخدمة الخلفية، ولا تبلغ عن نجاح وهمي أبداً.

## 4. ترتيب الاعتماديات (المسار الحرج)

```
الأسبوع 1   E1: المستودع + الشبكات + Postgres/OpenSearch     E5: العقود + تصميم القواعد     E4: مسودة المخطط
الأسبوع 2   E4: المخطط النهائي ← E5: هيكل الـ API             E1: إنشاء أجهزة الضحايا وأخذ Snapshot
            E2: تثبيت الوكلاء على أجهزة الضحايا (بعد إنشائها)  E3: Suricata على واجهة المختبر
            E1: إضافة خدمات MISP/TheHive/Cortex إلى compose ← E6: يهيئها
الأسبوع 3+  موصلات E2 و E3 و E6 تحتاج الـ API والعقود
الأسبوع 7+  تكامل سير العمل يحتاج الموصلات وفحص الموافقة (E4)
```

أي وحدة تحتاج مخرجات من أسبوع لاحق هي خطأ في التخطيط، ويُصحَّح التاريخ لا الكود.

## 5. قواعد العمل

1. الفرع: `feature/<module>-<task>`، ثم PR إلى `develop`. لا أحد يدفع مباشرة إلى `main` أو `develop`.
2. المراجعة: مراجع من الوحدة المالكة + مهندس آخر. E1 **ليس** مراجعاً إلزامياً لكل PR (هذا جعله عنق زجاجة). يراجع E1 تغييرات البنية التحتية وcompose والمخطط.
3. النتائج المقاسة تُسجَّل كما هي. الأرقام المستهدفة تُكتب كأهداف، لا كنتائج محسومة مسبقاً.
4. البيانات الاصطناعية للتدريب الأولي والاختبارات فقط. الدقة المعلنة تأتي من تشغيلات حقيقية في المختبر.
5. الاجتماع اليومي 15 دقيقة، والمراجعة الأسبوعية 60 دقيقة.

## 6. بنود مفتوحة (غير منفذة بعد)

- جلب تنبيهات Wazuh (يحتاج نقطة الـ indexer) وموصلا Velociraptor/osquery (E2).
- موصلا Arkime وEveBox وخط الفهرسة في OpenSearch (E3).
- مراحل جمع Volatility من 1 إلى 10 بالكامل (E4). المنفذ حالياً هو ترتيب المراحل فقط.
- موصلات TheHive وCortex وCaldera (E6). موصل MISP منفذ.
- Playbooks على Shuffle وn8n (E5)، وتوليد التقارير (E4/E5/E7)، وصفحات الواجهة (E7).
- خدمات Docker غير موجودة بعد في `docker-compose.yml`: Wazuh، Suricata، Velociraptor، TheHive، Cortex، MISP، Shuffle، n8n، CyberChef، EveBox، Caldera، Arkime، Portainer، FleetDM. تُضاف كل خدمة مع ملف Dockerfile أو إعداد الصورة الرسمية الخاص بها.
