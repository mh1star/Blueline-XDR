# 🔍 دليل التنفيذ الأسبوعي — E4 (زكريا): التحري الجنائي وسلسلة الحيازة

**ملفاتك:** `forensics-module/` و`platform-core/auth/consent_validator.py` (فحص الموافقة الوحيد في المشروع) والمشاركة في `schema.sql`.
**موجود:** `forensics-hub/session_manager.py`، `evidence-collector/volatility_order.py` (`get_collection_plan`).
**تستخدم:** `platform-core/shared/hash_utils.py` (`calculate_sha256`)، وجدولي `custody_chain` و`consents`.

**قاعدة مهمة:** جمع الأدلة **متسلسل** حسب ترتيب التطاير. التحليل يمكن أن يكون متوازياً مع الجمع.

---

## الأسبوع 1: التصميم
1. اقرأ ISO/IEC 27037 وRFC 3227 (ترتيب التطاير).
2. راجع جداول `artifacts` و`custody_chain` و`consents` في `schema.sql`.
3. اكتب `forensics-module/docs/design.md`: ما يُخزن في كل جدول، ومن يكتب فيه.

**القبول:** وثيقة التصميم تطابق المخطط الحالي.

## الأسبوع 2: الجلسات والموافقة
1. استخدم فحص الموافقة الموحد:
   ```python
   from consent_validator import ConsentValidator
   from session_manager import ForensicsSessionManager
   ForensicsSessionManager(ConsentValidator()).start_investigation(case_id, host, analyst, consents)
   ```
2. اكتب `forensics-module/tests/test_session_consent.py`: موافقة سارية تنجح، وموافقة لجهاز آخر أو منتهية تُرفض بـ `ConsentError`.

**القبول:** الاختبارات تمر، ولا يوجد نسخة ثانية من فحص الموافقة في المشروع.

## الأسبوع 3: المراحل 1-3
1. أنشئ `evidence-collector/memory_collector.py` و`process_collector.py` و`network_collector.py`.
2. كل مُخرَج: احسب بصمته فوراً بـ `calculate_sha256`، واكتب الملف في `evidence_store/` (بالصلاحيات الخاصة بك).
3. وفّر للوحدة دالة تنفّذ المراحل بالترتيب من `get_collection_plan()`.

**القبول:** تشغيل على جهاز الضحية ينتج ملفات المراحل 1-3، وكل ملف له بصمة في `custody_chain`.

## الأسبوع 4: المراحل 4-10
1. أنشئ collectors للمراحل المتبقية: `log_collector.py` (السجلات)، `file_collector.py` (الملفات المؤقتة)، وغيرها حسب `VOLATILITY_PLAN`.
2. **التنفيذ متسلسل.** يمكن تحليل مخرجات المراحل المكتملة بالتوازي مع جمع المراحل التالية، لكن لا تجمع مرحلتين في نفس الوقت.

**القبول:** المراحل العشر تُنفَّذ بالترتيب، والسجل يُظهر الترتيب الزمني.

## الأسبوع 5: العينات الفرعية
1. `sub-artifact-extractor/extractor.py`:
   - ZIP: استخدم `zipfile` مع فحص المسارات (منع zip-slip) وحد أقصى لحجم الملف.
   - الذاكرة: استخرج العمليات والاتصالات من الملف الخام.
2. `parent_linker.py`: اربط كل عينة فرعية بـ `parent_id`.
3. تأكد من 6 أنواع مخرجات على الأقل من مصدر واحد.

**القبول:** أرشيف فيه ملفات متعددة يُفكَّك، وكل عينة لها `parent_id`، ومسار زاحف (`../`) مرفوض.

## الأسبوع 6: سلسلة الحيازة
1. `chain-of-custody/custody_logger.py`: أضف صفاً إلى `custody_chain` لكل انتقال أو فحص (`step`، `action`، `actor_id`، `hash_before`، `hash_after`، `location`).
2. `chain-of-custody/hash_verifier.py`: قبل الإرسال احسب `hash_before`، وبعد الاستلام `hash_after`. عند الاختلاف ضع الحالة `Tampered` وأطلق تنبيهاً.
3. تحقق من أن جدول `custody_chain` يرفض التعديل (الـ trigger في `schema.sql`): `UPDATE custody_chain SET note='x';` يجب أن يفشل.

**القبول:** اختبار تعديل ملف يكشف الاختلاف، والـ trigger يمنع التعديل.

## الأسبوع 7: CyberChef
1. `cyberchef-connector/connector.py`: إرسال وصفة إلى حاوية CyberChef.
2. `recipe_templates/`: وصفات JSON لفك Base64، واستخراج النصوص من الذاكرة (strings)، وفك Hex.
3. اربط النتيجة ببطاقة العينة (`results` table).

**القبول:** وصفة Base64 تُرجع النص الأصلي على عينة اختبار.

## الأسبوع 8: التكامل مع E5
1. أرسل كل عينة إلى محرك التوجيه كـ `Artifact` (من `schemas/contracts.py`).
2. تحقق: الملفات التنفيذية تذهب إلى `malware_analysis`، والعناوين إلى `misp`.
3. اربط تقارير الأدوات الخارجية برقم العينة الأصلي.

## الأسبوع 9: واجهات التحري (PR إلى E5)
أنشئ `platform-core/api-gateway/routers/forensics.py`:
- `POST/GET /api/v1/forensics/sessions`
- `GET /api/v1/forensics/artifacts/{id}/tree`
- `GET /api/v1/forensics/artifacts/{id}/custody`
- الخط الزمني: قائمة مرتبة تصاعدياً بـ UTC.

## الأسبوع 10: تقرير التحري
1. مولد التقرير (PDF وJSON) يحوي: بيانات الجهاز، نوع المصدر، جدول العينات الفرعية، بصمات SHA-256، ملخص المحللات، توقيع المحلل.
2. أضف مكتبة PDF إلى `requirements.txt` بعد الاتفاق مع E1.

**القبول:** تقرير يُولَّد من بيانات حقيقية لجلسة تجريبية.

## الأسبوع 11: الاختبارات
`test_consent_checker`، `test_volatility_order`، `test_hash_verifier`، `test_sub_artifacts`، تغطية 80%.

## الأسبوع 12: السيناريوهات 1-3
1. نفّذ جلسة كاملة على الضحية.
2. احسب بصمة الجهاز قبل وبعد القراءة وسجّلهما.
3. تأكد أن الترتيب الزمني للجمع صحيح.

## الأسبوع 13: السيناريوهات 4-6
1. جمع الأدلة لسيناريو C2 وتعطيل الحماية.
2. استخرج العينات الفرعية، وسجّل دقة التوجيه لـ E5.

## الأسبوع 14: القياس
1. احسب: `اكتمال الحيازة = عدد العينات التي لها hash_before و hash_after / إجمالي العينات`.
2. سجّل النتيجة كما هي، حتى لو قلّت عن 100%، واشرح السبب.

## الأسبوع 15: التوثيق
1. توثيق خوارزمية الجمع ومخطط المراحل.
2. الملحق A: نموذج الموافقة المستخدم في الاختبار.

## الأسبوع 16: المراجعة والعرض
1. راجع كود E5 بتعليقات PR.
2. اعرض في الحي: رفض جلسة بلا موافقة، وجمع أدلة، وإثبات بصمة.

---
**قاعدة:** لا تُعدَّل أي ملف في `evidence_store` إلا عبر مسار الحيازة. ولا تُحذف أي عينة مشبوهة من المختبر إلا بعد التوثيق.
