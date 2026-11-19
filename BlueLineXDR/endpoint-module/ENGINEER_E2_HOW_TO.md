# 🖥️ دليل التنفيذ الأسبوعي — E2 (نبراس): نقاط النهاية وهندسة الكشف

**ملفاتك:** `endpoint-module/` (موصلات Wazuh وVelociraptor وosquery، وقواعد Sigma/YARA، والاختبارات)
**تستخدم:** `platform-core/schemas/contracts.py` (عقد `NormalizedAlert`) لا تنسخه.
**تشغيل الاختبارات:** `make test`

---

## الأسبوع 1: دراسة الواجهات
1. اقرأ توثيق Wazuh API 4.x، وخصوصاً `POST /security/user/authenticate?raw=true`.
2. ادرس VQL وطريقة استدعائها من Python (`pyvelociraptor`).
3. ادرس osquery وكيفية تشغيل استعلام واحد.
4. احفظ الملاحظات في `endpoint-module/docs/api-notes.md` مع أمثلة `curl`.

**القبول:** `curl -u user:pass -X POST https://<wazuh>:55000/security/user/authenticate?raw=true` يُرجع توكناً.

## الأسبوع 2: تثبيت الوكلاء على الضحايا
**المدخل:** أجهزة الضحايا من E1 (الأسبوع 2).
1. ثبّت Wazuh Agent على Windows 10 وUbuntu مع عنوان الـ manager.
2. تحقق من الحالة: `GET /agents` يُظهر `Active`.
3. ثبّت Velociraptor client، واختبر استعلاماً بسيطاً من الخادم.
4. شغّل osquery daemon، وتحقق من وصول قياسات العمليات.

**القبول:** الوكيلان `Active`، واستعلام VQL يُرجع نتيجة.

## الأسبوع 3: موصل Wazuh والتطبيع
1. في `wazuh-connector/connector.py` نفّذ جلب التنبيهات من مصدر التنبيهات (indexer أو ملف `alerts.json`)، مع تتبع آخر معرّف لمنع التكرار.
2. أنشئ `wazuh-connector/alert_normalizer.py`: حوّل `rule.level` إلى `Severity` (0-3 low، 4-7 medium، 8-11 high، 12+ critical)، واستخرج `agent.name` كـ `host_id`، و`rule.mitre.id` كـ `technique_id`، ومسار الملف والعملية والمستخدم إلى `indicators` أو `raw_data`.
3. اختبر على 20 تنبيهاً حقيقياً من المختبر، واكتب `endpoint-module/tests/test_alert_normalizer.py`.

**القبول:** 20 من 20 تنبيهاً تُطبَّع إلى `NormalizedAlert` صالح، والاختبار يمر.

## الأسبوع 4: Velociraptor وosquery
1. `velociraptor-connector/connector.py`: اتصال gRPC وتنفيذ VQL.
2. أنشئ ملفات VQL في `vql_queries/`: `Windows.System.Pslist`، `Windows.Network.Netstat`، `Windows.Sys.StartupItems`.
3. `fleet-connector/connector.py`: إرسال SQL إلى osquery، مع حزم الاستعلام في `osquery_packs/`.
4. قِس زمن الاستجابة لاستعلام حي، والهدف أقل من ثانية.

**القبول:** كل استعلام يُرجع بيانات من الضحية، وزمنه مسجل.

## الأسبوع 5: قواعد الكشف للسيناريوهات 1-3
1. **السيناريو 1 (T1059.001):** PowerShell مع `-enc` أو `Invoke-Expression` أو `DownloadString`، بصيغة Sigma في `detection-rules/sigma/`.
2. **السيناريو 2 (T1053.005، T1543.003):** `schtasks.exe /create` أو `sc.exe create`.
3. **السيناريو 3 (T1003.001):** قراءة `SAM` أو الوصول إلى LSASS.
4. ترجم القواعد إلى Wazuh XML في `detection-rules/custom/` ثم `rules/local_rules.xml`.
5. اكتب قواعد YARA لملفات `%TEMP%` في `detection-rules/yara/`.

**القبول:** 15 قاعدة على الأقل، وكل قاعدة تشير إلى معرّف MITRE.

## الأسبوع 6: قواعد السيناريوهات 4-6
1. **السيناريو 4 (T1021.002):** SMB أو WMI أو WinRM بين جهازين.
2. **السيناريو 5 (T1071.001):** اتصال دوري بالإنترنت (Beaconing).
3. **السيناريو 6 (T1562.001، T1486):** `net stop` لخدمة أمنية، أو تعديل جماعي للملفات.
4. ادمج القواعد في Wazuh Manager وأعد تشغيله.
5. شغّل أنشطة عادية للمستخدم، وسجّل الإنذارات الكاذبة.

**القبول:** 30 قاعدة على الأقل، وقائمة الإنذارات الكاذبة من النشاط العادي موثقة.

## الأسبوع 7: التكامل مع البوابة
1. أرسل التنبيهات المطبّعة إلى `POST /api/v1/alerts` بالترويسة `X-API-Token` من متغير بيئة.
2. ضع اختبار تكامل في `testing/integration-tests/` يتأكد أن كل تنبيه يصل دون فقد.

**القبول:** التنبيهات الـ 20 تصل إلى الـ API ويمكن قراءتها عبر `GET /api/v1/alerts`.

## الأسبوع 8: التنسيق مع E5 وE7
1. تأكد أن الحقول تطابق شروط التوجيه (`kind`، `extension`، `source`، `severity`).
2. زوّد E7 بـ 50 تنبيهاً خاماً من المختبر لتصنيفها.
3. راجع أن التقنيات مطابقة لمصفوفة ATT&CK.

**القبول:** E7 استلم العينات، ومعرّفات التقنيات مراجعة.

## الأسبوع 9: واجهة بيانات الأجهزة
1. أنشئ `platform-core/api-gateway/routers/endpoints.py` عبر PR إلى E5.
2. Endpoints: `GET /api/v1/endpoints` و`GET /api/v1/endpoints/{id}/alerts` و`POST /api/v1/endpoints/{id}/isolate`.
3. **مهم:** `isolate` لا ينفذ العزل؛ ينشئ طلب اعتماد عبر `ApprovalStore.create("ISOLATE_HOST", ...)` فقط.

**القبول:** `isolate` يُرجع `PENDING` ولا يغيّر حالة الجهاز.

## الأسبوع 10: الاستجابة النشطة
1. اكتب سكربت Wazuh Active Response للعزل (إيقاف الشبكة إلا لاتصال الـ manager) وسكربت إنهاء PID.
2. يجب أن يرفض السكربت التنفيذ إذا لم يُمرَّر معرّف اعتماد معتمد.

**القبول:** تشغيل السكربت بدون اعتماد يفشل، وبالاعتماد ينجح.

## الأسبوع 11: اختبارات الوحدة
1. اكتب `endpoint-module/tests/test_wazuh_connector.py` (انقطاع الاتصال واستعادته) و`test_detection_rules.py`.
2. `pip install pytest-cov` ثم `pytest --cov=endpoint-module`.

**القبول:** تغطية 80% على الأقل للموصلات والمطبّع.

## الأسبوع 12: قياس MTTD للسيناريوهات 1-3
1. شغّل السيناريو وسجّل وقت التنفيذ (من سجل المهاجم).
2. سجّل وقت ظهور التنبيه في `GET /api/v1/alerts`.
3. MTTD = الفرق بالثواني. اكتب النتيجة في `testing/metrics/results/mttd-s1-s3.csv` كما هي.

**القبول:** جدول بالقيم الفعلية، والهدف (أقل من 5 دقائق) يُقارَن به دون تعديل.

## الأسبوع 13: قياس MTTD للسيناريوهات 4-6
نفس خطوات الأسبوع 12، مع تسجيل الإنذارات الكاذبة.

## الأسبوع 14: ضبط القواعد
1. عدّل عتبات القواعد بناءً على نتائج الأسبوعين السابقين.
2. أعد التشغيل وسجّل النتيجة قبل وبعد.
3. سلّم E6 قائمة التقنيات المغطاة لحساب التغطية.

## الأسبوع 15: التوثيق
1. `endpoint-module/docs/rules.md`: جدول (اسم القاعدة، معرّف التقنية، الخطورة، المنطق).
2. `endpoint-module/docs/connectors.md`: كيفية إضافة موصل جديد.

## الأسبوع 16: المراجعة والعرض
1. راجع كود E3 بـ PR تعليقات.
2. تدرّب على عرض كشف حي عبر Wazuh.

---
**قواعد عامة:** لا تُرسل أي عينة برمجية خبيثة خارج شبكة `simul_net`. لا تستخدم بيانات اعتماد حقيقية في الملفات.
