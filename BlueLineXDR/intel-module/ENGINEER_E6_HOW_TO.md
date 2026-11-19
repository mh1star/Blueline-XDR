# 🎯 دليل التنفيذ الأسبوعي — E6 (محمد علي شماخ): استخبارات التهديد والحالات والتغطية

**ملفاتك:** `intel-module/` (MISP، TheHive، Cortex، Caldera، ATT&CK Navigator)، و`routers/intel.py` (عبر PR إلى E5).
**موجود:** `misp-connector/connector.py` (دالة `search_indicator` تستدعي `/attributes/restSearch`).
**قاعدة:** لا ترسل مؤشرات حساسة أو TLP:RED خارج المختبر. اضبط مستوى TLP لكل مشاركة.

---

## الأسبوع 1: الدراسة
1. STIX 2.1 وTAXII.
2. PyMISP.
3. TheHive 5 API (الحالات، المهام، المرصدات).
4. Cortex API (المحللات المتاحة بدون اشتراك).
5. اكتب `intel-module/docs/spec.md`.

## الأسبوع 2: تشغيل MISP وTheHive وCortex
1. اتفق مع E1 على صور الحاويات وأضفها إلى compose.
2. أنشئ مستخدماً محلياً في MISP ومفتاح API، وخزّنه في `.env` (لا في الكود).
3. حمّل مجموعات مؤشرات تجريبية تغطي السيناريوهات الستة.
4. فعّل في Cortex المحللات المفتوحة فقط، واربطه بـ TheHive.

**القبول:** `curl` إلى MISP بالمفتاح يُرجع 200.

## الأسبوع 3: موصل MISP
1. أضف `publish_ioc(value, type, event_info)` باستخدام PyMISP (إنشاء حدث ومرفق).
2. حدّد نوع المؤشر في `search_indicator` (IP، domain، MD5، SHA-256).
3. قِس زمن البحث المحلي، والهدف أقل من ثانية.

**القبول:** مؤشر منشور يُوجد بالبحث.

## الأسبوع 4: TheHive
`thehive-connector/`: `create_case(title, desc, severity, tags)`، `add_observables(case, list)`، ومزامنة الحالة (Open، In Progress، Resolved).

**القبول:** حالة تُنشأ في TheHive بعنوان ومرصدات صحيحة.

## الأسبوع 5: Cortex
`cortex-connector/analyzer_runner.py`: `run_analyzer(name, data)`، وتحويل النتيجة إلى Malicious أو Suspicious أو Safe، وحفظها في جدول `results`.

**القبول:** فحص IP معروف يُرجع تقييماً، وزمنه أقل من 10 ثوانٍ (NFR-03).

## الأسبوع 6: خط الإثراء
1. `enrichment/enrichment_pipeline.py`: استعلام MISP وCortex **بالتوازي** (ThreadPoolExecutor).
2. دمج النتائج في درجة سمعة مرجحة، وإضافة وسوم التكتيك.
3. اختبر على 50 مؤشراً متنوعاً.

**القبول:** 50 مؤشراً تُعالج، ونتيجة كل مؤشر محفوظة.

## الأسبوع 7: Caldera وATT&CK Navigator
1. `caldera-connector/adversary_profiles/`: ملفات للسيناريوهات الستة.
2. `operation_runner.py`: تشغيل عملية Caldera عبر REST.
3. **استخدم قدرات آمنة فقط** (لا تشفير حقيقي للملفات ولا برمجيات تدميرية).
4. `attack-navigator/layer_generator.py`: يخرج JSON بصيغة ATT&CK Navigator.

**القبول:** عملية Caldera تعمل على الضحية التجريبية، وملف الطبقة يُفتح في Navigator.

## الأسبوع 8: التكامل
1. أضف خط الإثراء إلى الخطوة 3 في سير العمل (عبر `connectors`).
2. عند تأكيد التنبيه، أنشئ حالة TheHive تلقائياً.
3. زوّد E7 بدرجات السمعة.

## الأسبوع 9: واجهة الاستخبارات (PR إلى E5)
`routers/intel.py`: `GET /api/v1/intel/lookup`، `GET /api/v1/intel/cases`، `GET /api/v1/intel/coverage`، وتصدير الطبقات لـ E7.

## الأسبوع 10: الخريطة الحرارية
1. `coverage_mapper.py`: اربط كل قاعدة من E2 وE3 بمعرّف تقنيتها.
2. اللون: أخضر (مغطى ومختبر)، أصفر (جزئي)، أحمر (فجوة).

## الأسبوع 11: الاختبارات
`test_misp_connector`، `test_thehive_connector`، `test_enrichment_pipeline` (بمحاكاة HTTP)، `test_caldera_connector`. التغطية 80%.

## الأسبوع 12: السيناريوهات 1-3 عبر Caldera
1. شغّل ملف الخصم للسيناريو 1 وسجّل استجابة النظام.
2. تأكد أن الإثراء حدث وأن الحالة تحدّثت في TheHive.

## الأسبوع 13: السيناريوهات 4-6 والتغطية
1. شغّل السيناريوهات 4-6.
2. **التغطية** = عدد التقنيات المغطاة بقاعدة مختبرة / عدد التقنيات المستهدفة.
3. سجّل النسبة كما هي. الهدف 81% على الأقل.

## الأسبوع 14: التحسين
1. حدّد الفجوات، واطلب من E2 وE3 قواعد تسد كل فجوة.
2. أعد القياس، وسجّل النتيجة **الفعلية** قبل وبعد.

## الأسبوع 15: التوثيق
1. جدول مواءمة القواعد مع ATT&CK.
2. وثيقة إعداد تكامل MISP وTheHive وCortex وضوابط TLP.

## الأسبوع 16: المراجعة والعرض
1. راجع كود E7 بتعليقات PR.
2. اعرض: إثراء مؤشر، وفتح حالة في TheHive، والخريطة الحرارية.

---
**قاعدة:** المفاتيح في `.env` فقط. لا تُرفع أي بيانات مؤشرات حساسة إلى مستودع عام.
