# ⚡ دليل التنفيذ الأسبوعي — E5 (احمد): الأتمتة والـ API والاعتماد البشري

**ملفاتك:** `automation-module/` و`platform-core/api-gateway/` و`platform-core/schemas/` (العقود).
**موجود:** `routing-engine/rule_evaluator.py` (Algorithm 3.12)، `approval-system/approval_handler.py`، `incident-workflow/workflow_engine.py` (13 خطوة).
**قاعدة مطلقة:** الإجراء الحساس لا ينفذ إلا بعد `APPROVED`، ومرة واحدة فقط.

**تشغيل محلي للـ API:**
```
PYTHONPATH=platform-core:automation-module/routing-engine:automation-module/approval-system:automation-module/incident-workflow:forensics-module/forensics-hub \
API_TOKEN=test uvicorn main:app --app-dir platform-core/api-gateway --port 8000
```

---

## الأسبوع 1: التصميم
1. ادرس Algorithm 3.12 (التوجيه) و3.14 (سير العمل).
2. صمّم `routing_rules` مع E1 وE4 (الجدول موجود في `schema.sql`).
3. ادرس Shuffle webhooks وREST API.
4. اكتب `automation-module/docs/design.md`.

## الأسبوع 2: الـ API
1. وزّع endpoints الحالية من `main.py` إلى ملفات routers بـ `APIRouter`: `routers/cases.py`، `artifacts.py`، `alerts.py`، `approvals.py`.
2. أضف middleware لسجل التدقيق (`middleware/audit_log.py`) يكتب في `audit_events` عند كل كتابة.
3. اختبر بـ curl: إنشاء حالة، ثم عينة بالترويسة `X-API-Token`.

**القبول:** كل endpoint يعمل، والكتابة بدون توكن تُرفض بـ 401.

## الأسبوع 3: محرك التوجيه
1. أنشئ `routing-engine/rule_store.py`: تحميل القواعد من جدول `routing_rules` أو من JSON، مع رفض أي `target_tool` غير معروف (يفعل ذلك `RoutingRule` تلقائياً).
2. اختبر على 10 عينات مع تسمية متوقعة لكل منها.
3. شغّل `make test`.

**القبول:** كل العينات الـ 10 تُوجَّه كما هو متوقع، ونسبة الدقة مسجلة.

## الأسبوع 4: خطوات 1-5
1. في `IncidentWorkflowEngine.run` مرّر `connectors={"misp_enrich": ...}` (سيوفره E6).
2. الخطوات 1-5 تُسجَّل كلها في `history`.
3. الموصل الغائب يُبلَّغ `not_connected` ولا يُعطى نجاحاً وهمياً.

**القبول:** `history` يحوي الخطوات 1 إلى 5 بالترتيب.

## الأسبوع 5: نظام الاعتماد البشري
1. استبدل `ApprovalStore` في الذاكرة بجدول `approvals` عبر SQLAlchemy.
2. `GET /api/v1/approvals/pending` و`POST /api/v1/approvals/{id}/decide` (السبب إلزامي).
3. كل قرار يُسجَّل في `audit_events` مع هوية المحلل.
4. المهلة: الطلب يصبح `EXPIRED` تلقائياً بعد `expires_at`.

**القبول:** اختبار `test_approval_handler` يمر، وقرار بدون سبب يُرفض.

## الأسبوع 6: أدلة Shuffle
1. أنشئ 4 ملفات في `shuffle-connector/playbooks/`: `isolate_host.json`، `block_ip.json`، `disable_account.json`، `enrich_ioc.json`.
2. الـ API يستدعي Shuffle **فقط** بعد أن يكون الطلب `APPROVED`، عبر `resume_after_decision`.
3. Playbook العزل يستدعي سكربت Wazuh Active Response (من E2).

**القبول:** طلب مرفوض لا يستدعي Shuffle، وطلب موافَق عليه يستدعيه مرة واحدة.

## الأسبوع 7: الخطوات 6-13 وn8n
1. الخطوات 6-13 عبر الموصلات (جمع الأدلة من E4، الخط الزمني، MITRE، التقارير، KPIs).
2. ملفات n8n في `n8n-connector/workflows/`: `daily_report.json`، `weekly_summary.json`، `alert_escalation.json`.

**القبول:** سير العمل يصل إلى `Completed` على حالة تجريبية موافَق عليها.

## الأسبوع 8: التكامل
1. ربط مخرجات E2/E3 عبر `POST /api/v1/alerts` إلى تشغيل سير العمل.
2. ربط E4 (العينات)، وE6 (TheHive وMISP)، وE7 (`/api/v1/ai/classify`).
3. اختبر تعطل خدمة AI: النظام يكمل بالقواعد.

**القبول:** تنبيه من E2 يصل حتى الخطوة 10 ويتوقف بانتظار الاعتماد.

## الأسبوع 9: واجهات الاعتماد (`routers/approvals.py`)
1. `GET /api/v1/workflows/{id}` يُظهر الخطوة الحالية ونسبة التقدم.
2. تأكد أن `decide` يحدّث حالة سير العمل المرتبط.

## الأسبوع 10: التقارير
1. قوالب في `frontend/report-templates/`: `technical_report.html` (تفاصيل الحادثة، الخط الزمني، الأدلة، البصمات، الإجراءات) و`executive_report.html` (ملخص غير تقني).
2. الملخص التنفيذي يأخذ نصه من E7 (`IncidentNarratorAI`) مع بيانات حقيقية.
3. تصدير PDF (WeasyPrint بعد الاتفاق مع E1).

**القبول:** تقرير يُولَّد بعد إغلاق حالة تجريبية.

## الأسبوع 11: الاختبارات
1. انقل `test_rule_evaluator`، `test_approval_handler`، `test_workflow` إلى `automation-module/tests/`.
2. أضف اختباراً: تنفيذ إجراء حساس بدون اعتماد **يجب أن يفشل** (وهو موجود في `test_workflow`).
3. قِس زمن دورة التوجيه، والهدف أقل من 5 ثوانٍ (NFR-04).

## الأسبوع 12: السيناريوهات 1-3
1. شغّل سير العمل كاملاً.
2. قِس **MTTC** = الزمن من أول تنبيه حتى تنفيذ العزل بعد الاعتماد.
3. تأكد أن النظام توقف عند الخطوة 10 قبل الموافقة.

## الأسبوع 13: السيناريوهات 4-6 والقياس
احسب من السجلات (لا تقدّر):
- **ف1:** انخفاض MTTC مقارنةً بالوضع اليدوي (الهدف 50%).
- **ف2:** دقة التوجيه = الصحيح / الإجمالي (الهدف 90%).
- **ف4:** نسبة الخطوات الآلية (الهدف 60%)، وعدد الإجراءات الحساسة المنفذة بدون `APPROVED` (يجب أن يكون **صفراً**).

سجّل النتائج كما هي في `testing/metrics/results/`.

## الأسبوع 14: الاختناقات
1. راجع أبطأ استدعاء API وحسّنه.
2. تأكد أن التقرير الفني يُنتج في أقل من دقيقتين (NFR-06).

## الأسبوع 15: التوثيق
1. OpenAPI تلقائياً على `/docs`، مع وصف لكل endpoint.
2. وثيقة الخوارزميات ومخططات النشاط للتوجيه والسير الـ 13.

## الأسبوع 16: المراجعة والعرض
1. راجع كود E4 بتعليقات PR.
2. اعرض حياً: سير العمل يتوقف عند العزل، ثم ينفذ بعد الموافقة.

---
**قاعدة:** لا تضف أي مسار تنفيذ لإجراء حساس يتجاوز `ApprovalStore`.
