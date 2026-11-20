# 🌐 دليل التنفيذ الأسبوعي — E3 (محمد طاهر): الشبكة والسجلات

**ملفاتك:** `network-module/` (Suricata وArkime وEveBox، وخط السجلات، واختبارات UTC)
**موجود بالفعل:** `suricata-connector/connector.py` (قراءة EVE وتطبيع `normalize_eve_alert`). التحقق من التوقيت في `parse_timestamp_utc`.
**تستخدم:** `platform-core/shared/hash_utils.py` (SHA-256) و`platform-core/schemas/contracts.py`.

---

## الأسبوع 1: دراسة التنسيقات
1. ادرس أنواع أحداث EVE: `alert` و`dns` و`http` و`flow` و`tls`.
2. احفظ عينة من كل نوع في `network-module/samples/` (ملفات JSON).
3. ادرس Arkime REST API لاستخراج الجلسات حسب IP والمدى الزمني.
4. اختبر الاتصال بـ OpenSearch من بايثون: `OpenSearch(hosts=..., use_ssl=True)` ثم `client.info()`.

**القبول:** وثيقة `network-module/docs/eve-format.md` فيها الحقول الإلزامية لكل نوع.

## الأسبوع 2: Suricata
1. في الحاوية عدّل `suricata.yaml`: الواجهة الداخلية، وفعّل `eve-log` بأنواع `alert` و`flow` و`dns` و`http` و`tls`.
2. حدّث القواعد: `suricata-update` (ET Open).
3. ولّد حركة اختبار من المختبر (`curl`، `nmap` على الشبكة المعزولة فقط).
4. تحقق من وجود أسطر في `/var/log/suricata/eve.json`.

**القبول:** `eve.json` يحتوي سجلات من الأنواع الخمسة.

## الأسبوع 3: موصل Suricata
1. الموصل جاهز. اختبره على ملف العينة: `SuricataEVEConnector("samples/eve.json").tail_alerts()`.
2. انقل الاختبارات إلى `network-module/tests/test_suricata_connector.py` (هي موجودة حالياً في `platform-core/tests/test_connectors.py`).
3. تحقق أن سطور JSON التالفة تُتخطى دون توقف.

**القبول:** كل تنبيه في العينة يصبح `NormalizedAlert` بخطورة صحيحة (1 → high، 2 → medium، 3 → low).

## الأسبوع 4: خط السجلات وقوالب الفهرسة
1. في `log-pipeline/index_templates/` أنشئ قوالب لـ `blueline-alerts-*`، و`blueline-network-*`، و`blueline-endpoints-*` مع أنواع الحقول (`date` للطوابع الزمنية، `ip` لعناوين IP، `keyword` للمعرّفات).
2. اكتب `log-pipeline/opensearch_indexer.py`: دالة `bulk_index(docs, index)` تستخدم `helpers.bulk`.
3. أنشئ سياسة ISM لأرشفة الفهارس القديمة (مثلاً بعد 30 يوماً).
4. قِس زمن الفهرسة لـ 1000 وثيقة.

**القبول:** القوالب تُطبَّق، والفهرسة لـ 1000 وثيقة تُقاس وتُسجَّل.

## الأسبوع 5: Arkime والـ PCAP
1. اربط Arkime بواجهة الالتقاط داخل المختبر.
2. `arkime-connector/connector.py`: بحث الجلسات بـ `src_ip` و`dest_ip` والمدى الزمني.
3. `arkime-connector/pcap_handler.py`: تصدير ملف PCAP للجلسة، ثم احسب بصمته بـ `calculate_sha256`.
4. أرسل الملف إلى E4 مع بيان (`manifest.json`) يحوي البصمة والمصدر والوقت.

**القبول:** PCAP لجلسة مشبوهة يُصدَّر، وبصمته مطابقة عند إعادة الحساب.

## الأسبوع 6: توقيت UTC
1. `log-pipeline/timestamp_normalizer.py` يعالج:
   - Suricata: `2026-11-14T07:00:15.123456+0000`
   - Syslog: `Nov 14 07:00:15` (السنة والمنطقة من الإعداد)
   - Windows: `2026-11-14 07:00:15.000`
   - Epoch بالمللي ثانية
2. الناتج دائماً `YYYY-MM-DDTHH:MM:SS.ffffffZ`.
3. اكتب `network-module/tests/test_timestamp_normalizer.py` بحالات لكل صيغة، وحالة فرق منطقة زمنية `+0300`.

**القبول:** كل الصيغ تعطي نفس الوقت المكافئ بـ UTC.

## الأسبوع 7: EveBox والربط بالبوابة
1. `evebox-connector/connector.py`: ربط عرض التنبيهات.
2. `evebox-connector/alert_forwarder.py`: أرسل التنبيهات عالية الخطورة إلى `POST /api/v1/alerts` بالترويسة `X-API-Token`.
3. قِس الزمن من التنبيه حتى وصوله للبوابة، والهدف أقل من ثانيتين.

**القبول:** تنبيه اختبار يصل إلى البوابة خلال ثانيتين.

## الأسبوع 8: التكامل
1. تأكد أن التنبيهات تحمل IPs في `indicators` (لإثراء E6).
2. نسّق مع E6 لربط IPs بـ MISP.
3. تحقق أن محرك التوجيه يرسل PCAP إلى E4.

## الأسبوع 9: واجهات الشبكة (PR إلى E5)
أنشئ `platform-core/api-gateway/routers/network.py`:
- `GET /api/v1/network/alerts`
- `GET /api/v1/network/search?start=&end=&ip=` (استعلام OpenSearch مع فلترة زمنية)
- `GET /api/v1/network/pcap/{session_id}`

**القبول:** استعلام البحث يُرجع نتائج في أقل من ثانيتين (NFR-01).

## الأسبوع 10: لوحات OpenSearch Dashboards
1. أنشئ اللوحات: توزيع البروتوكولات، أكثر IPs مصدراً للتنبيهات، كثافة الحركة زمنياً.
2. صدّر الكائنات (saved objects) إلى `log-pipeline/dashboards/`.
3. أرسل لـ E7 روابط التضمين أو ملف الإعداد.

## الأسبوع 11: الاختبارات
1. `test_eve_parser` بصيغ مختلفة، `test_arkime_connector` (بمحاكاة HTTP)، `test_timestamp_normalizer`.
2. اختبار إعادة الاتصال: أوقف OpenSearch مؤقتاً، والموصل يعيد المحاولة دون أن ينهار.
3. التغطية أكثر من 80%.

## الأسبوع 12: الشبكة في السيناريوهات 1-3
1. راقب حركة الشبكة أثناء السيناريو (الأمر المشبوه يليه اتصال خارجي).
2. تحقق أن Suricata أنتج تنبيهاً.
3. قِس زمن وصول التنبيه إلى المنصة، وقارنه بزمن تنبيه E2 على نفس الحدث.

**القبول:** جدول بالأزمنة الفعلية.

## الأسبوع 13: الشبكة في السيناريوهات 4-6
1. راقب SMB/RPC في الحركة الجانبية.
2. تحقق من كشف Beaconing بقواعد Suricata المخصصة.
3. صدّر PCAP لكل سيناريو مع البصمات إلى E4.

## الأسبوع 14: الاستعلامات
1. احذف الحقول الزائدة من الفهارس.
2. قِس زمن البحث النموذجي (أقل من ثانيتين تحت الضغط) قبل وبعد الضبط.

## الأسبوع 15: التوثيق
1. `network-module/docs/architecture.md`: مخطط تدفق السجلات من المصدر إلى الفهرسة.
2. واجهات API وقوالب الفهارس.
3. قسم شبكة المختبر وضوابط السلامة للتقرير.

## الأسبوع 16: المراجعة
1. راجع كود E2 بتعليقات PR.
2. ساعد في عرض جلسة اعتراض حي.

---
**قاعدة:** لا تفتح أي منفذ للشبكة خارج `simul_net` أثناء السيناريوهات.
