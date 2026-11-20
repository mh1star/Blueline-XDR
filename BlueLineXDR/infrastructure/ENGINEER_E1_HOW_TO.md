# 🛠️ دليل التنفيذ الأسبوعي — E1 (شهاب الدين): البنية التحتية وقيادة المشروع

**ملفاتك:** `infrastructure/`، `docker-compose.yml`، `.env.example`، `Makefile`، `.gitignore`، `platform-core/data-model/schema.sql`
**قاعدة:** لا تُرفع أي ملفات `.env` أو مفاتيح. كل تغيير عبر فرع `feature/e1-<task>` ثم PR إلى `develop`.

---

## الأسبوع 1: المستودع والخدمات الأساسية
**الهدف:** مستودع جاهز، وPostgreSQL وOpenSearch يعملان.
1. أنشئ الفرعين `main` و`develop`، وتأكد أن `.gitignore` يستبعد `.env` والمفاتيح والأدلة.
2. `cp .env.example .env` ثم املأ `DB_PASS` و`API_TOKEN` و`OPENSEARCH_ADMIN_PASS` بقيم قوية.
3. شغّل الخدمتين فقط: `docker compose up -d postgres opensearch`
4. تحقق: `docker compose ps` يُظهر الحالة `running`، ثم `docker exec blueline_postgres psql -U $DB_USER -d $DB_NAME -c '\dt'` يعرض الجداول.

**معيار القبول:** الخدمتان تعملان، وجدول `\dt` يعرض `users, cases, artifacts, results, audit_events, routing_rules, custody_chain, consents, alerts, approvals, endpoints`.
**التسليم إلى E4 وE5:** تأكيد أن المخطط مُحمَّل.

## الأسبوع 2: TLS وأجهزة الضحايا
**الهدف:** اتصال مشفر، وأجهزة اختبار جاهزة.
1. اكتب `infrastructure/certs/generate-certs.sh`: ينشئ CA ذاتي التوقيع، ثم شهادة لكل خدمة عبر `openssl req -x509` و`openssl x509 -req -CA`.
2. أنشئ جهازي الضحايا (Windows 10 وUbuntu 22.04) على شبكة داخلية معزولة (Host-only).
3. خذ Snapshot باسم `clean-baseline` لكل جهاز بعد التحديث الأولي.
4. أضف MISP وTheHive وCortex إلى compose **بعد** اتفاق E6 على الصور (لا تضف خدمة بلا Dockerfile أو صورة رسمية محددة).
5. تحقق من عدم انكشاف المنافذ: `nmap -p 5432,9200 <IP-المضيف>` يجب أن يُظهر `filtered` أو `closed`.

**معيار القبول:** الشهادات تُولَّد بأمر واحد، والـ Snapshot موجود، ولا منفذ قاعدة بيانات مفتوح للخارج.
**التسليم إلى E2:** جهازا الضحايا جاهزان ومعرّفا IP.

## الأسبوع 3: فحص الصحة وMakefile
**الهدف:** أمر واحد يعرض حالة كل خدمة.
1. اكتب `infrastructure/scripts/healthcheck.sh`: يستدعي `curl -fsS` لكل عنوان صحة (مثلاً `http://localhost:8000/health`، و`curl` على OpenSearch `/_cluster/health`)، ويطبع `healthy` أو `unhealthy`.
2. أضف الهدف `health` إلى `Makefile`: `bash infrastructure/scripts/healthcheck.sh`.
3. أضف `healthcheck:` في compose للخدمات التي تدعمه.

**معيار القبول:** السكربت يُرجع 0 عند عمل كل الخدمات، وغير صفر عند إيقاف إحداها.
**التسليم:** إشعار E2 وE3 وE4 وE6 بجاهزية الخوادم.

## الأسبوع 4: الموارد والتخزين والأدلة
**الهدف:** حدود موارد، وحماية مخزن الأدلة.
1. أضف `mem_limit` و`cpus` لكل خدمة في compose.
2. تأكد أن `evidence_store` يُربط بالحاويات التحليلية بـ `:ro`، ولا يكتب فيه إلا خدمة E4.
3. اختبر: من حاوية تحليلية، `touch /evidence/test` يجب أن يفشل.
4. راقب الاستهلاك: `docker stats --no-stream`.

**معيار القبول:** لا تتجاوز الحاويات حدودها، والكتابة على الأدلة من غير E4 مرفوضة.

## الأسبوع 5: التحقق من مسار الشبكة
**الهدف:** حركة الضحايا تمر عبر Suricata.
1. تأكد أن Suricata يرى الحركة على الواجهة الداخلية.
2. من جهاز الضحية نفّذ `curl http://example.local` ثم افحص `eve.json` عن سجل `http`.
3. وثّق الواجهة المستخدمة وأوامر الفحص في `infrastructure/docs/network-check.md`.

**معيار القبول:** سجل HTTP أو flow يظهر في `eve.json` لكل حركة اختبار.

## الأسبوع 6: النسخ الاحتياطي والاستعادة
**الهدف:** نسخ يمكن استعادتها.
1. اكتب `infrastructure/scripts/backup.sh`: `docker exec blueline_postgres pg_dump -U $DB_USER $DB_NAME > backups/db-$(date +%F).sql`، ولقطة OpenSearch عبر `_snapshot`.
2. اكتب `infrastructure/scripts/restore.sh` يستعيد آخر نسخة إلى قاعدة فارغة.
3. أضف `logging: options: max-size: "10m"` لكل خدمة (تدوير السجلات).
4. اختبر إعادة التشغيل: `docker kill blueline_api` ويجب أن تعود تلقائياً.

**معيار القبول:** الاستعادة على حاوية نظيفة تُرجع نفس عدد الصفوف.

## الأسبوع 7: التقسية
**الهدف:** تقليل الصلاحيات.
1. الـ Dockerfiles تعمل بالمستخدم `10001`. تحقق من المستقبل بـ `docker compose exec api-gateway id`.
2. أضف `cap_drop: [ALL]` لكل خدمة.
3. ضبط جدار الحماية المحلي (`ufw`) بالسماح بـ 443 وSSH فقط.
4. Portainer (إن أُضيف) على `mgmt_net` فقط مع كلمة مرور قوية.

**معيار القبول:** `docker inspect` يُظهر `CapDrop: [ALL]`، وتقرير التدقيق يذكر NFR-10 إلى NFR-13.

## الأسبوع 8: التكامل الشبكي
**الهدف:** الخدمات تتواصل بالأسماء.
1. من `api-gateway` نفّذ `getent hosts postgres` و`curl http://ai-engine:8005/health`.
2. قِس زمن الاستجابة: `docker exec blueline_api python -c "import time,socket;..."` أو `ping -c 20`، والمتوسط يجب أن يكون أقل من 10 ms.

**معيار القبول:** جدول بالزمن بين كل زوج خدمات.

## الأسبوع 9: البوابة العكسية (Nginx)
**الهدف:** مدخل واحد آمن.
1. اكتب `infrastructure/docker/nginx/nginx.conf`:
   - `location /` → لوحة SOC (E7)
   - `location /api/` → `api-gateway:8000`
   - لا توجد أي مسار إلى OpenSearch.
2. أضف TLS وترويسات `Strict-Transport-Security` و`X-Frame-Options` و`Content-Security-Policy`.
3. أضف الخدمة إلى compose، ونشر المنفذ 443 فقط.

**معيار القبول:** `curl -k https://localhost/api/health` يعمل، و`curl -k https://localhost:9200` لا يعمل.

## الأسبوع 10: الحمل
**الهدف:** المنصة تتحمل دفعات التنبيهات.
1. اكتب `testing/integration-tests/load_alerts.py` يرسل تنبيهات إلى `POST /api/v1/alerts` بالترويسة `X-API-Token`.
2. شغّل بمعدلات تصاعدية وسجّل الأخطاء وزمن الاستجابة.
3. اضبط `OPENSEARCH_JAVA_OPTS` وحدود الذاكرة حسب النتائج.

**معيار القبول:** لا تُعاد تشغيل أي حاوية أثناء الاختبار، والنتائج محفوظة في `testing/metrics/results/`.

## الأسبوع 11: سكربت النشر الكامل
**الهدف:** بيئة من الصفر بأمر واحد.
1. اكتب `infrastructure/scripts/deploy.sh`:
   - تحقق من `docker` و`docker compose`
   - ولّد الشهادات إن لم تكن موجودة
   - `docker compose up -d --build`
   - انتظر الصحة عبر `healthcheck.sh`
2. اختبره: `docker compose down -v` ثم `bash infrastructure/scripts/deploy.sh`.

**معيار القبول:** يعيد البيئة كاملة من الصفر دون تدخل يدوي.

## الأسبوعان 12-13: إدارة الحالة أثناء السيناريوهات
**الهدف:** كل سيناريو يبدأ من حالة نظيفة.
1. قبل كل سيناريو: استعد Snapshot `clean-baseline` للأجهزة الوهمية.
2. أثناء التنفيذ: سجّل `docker stats` كل 30 ثانية في `testing/metrics/results/`.
3. تحقق من السجل: `SELECT count(*) FROM audit_events;` يجب أن يزداد.
4. **بعد الأسبوع 13:** من حاوية المهاجم، `curl -m 5 https://example.com` يجب أن يفشل (لا خروج من `simul_net`).

**معيار القبول:** سجل موارد لكل سيناريو، وصفر اتصال خارجي من `simul_net`.

## الأسبوع 14: المقاييس والتجميد
1. استخرج جداول الموارد والأداء للفصل الرابع.
2. راجع `audit_events` بحثاً عن أخطاء غير مسجلة.
3. أنشئ وسم `v1.0` بعد نجاح `deploy.sh`.

## الأسبوع 15: التوثيق
1. `docs/installation-guide.md`: خطوات التثبيت من الصفر مع الأوامر.
2. `docs/troubleshooting.md`: مشاكل شائعة (امتلاء القرص، شهادة منتهية، خدمة لا تعمل) مع الحل.
3. مخطط الشبكات السبع ووظيفة كل واحدة.

## الأسبوع 16: التسليم
1. اطلب من شخص خارج الفريق التثبيت باتباع الدليل فقط. سجّل كل نقطة غموض وصححها.
2. `git grep -iE "password|secret|token"` ولا توجد قيم حقيقية.
3. جهّز بيئة العرض الحي.

**معيار القبول:** التثبيت ينجح من شخص خارجي بالدليل وحده.
