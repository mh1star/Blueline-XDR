# 🛡️ BlueLineXDR

منصة مفتوحة المصدر للكشف والاستجابة الممتدة (XDR) والتحري الجنائي الرقمي، مع وحدة ذكاء اصطناعي مساعدة.
مشروع تخرج: جامعة الناصر، كلية الهندسة وعلوم الحاسوب، قسم الأمن السيبراني والتحري الرقمي.

## 📌 حالة المشروع (ما هو منفذ وما هو مخطط)

| الجزء | الحالة |
|---|---|
| عقود البيانات (`platform-core/schemas/`) | منفذ، ومختبر |
| محرك التوجيه (`automation-module/routing-engine`) | منفذ، ومختبر |
| الاعتماد البشري HITL (`automation-module/approval-system`) | منفذ، ومختبر |
| سير العمل 13 خطوة (`automation-module/incident-workflow`) | منفذ مع بوابات الموافقة؛ الخطوات التي تحتاج موصلات تُبلغ "غير متصل" |
| فحص الموافقة المستنيرة (`platform-core/auth`) | منفذ، ومختبر |
| ترتيب التطاير (`forensics-module/evidence-collector`) | ترتيب المراحل منفذ ومختبر؛ جمع الأدلة الفعلي مخطط |
| موصل Suricata (`network-module/suricata-connector`) | منفذ (قراءة EVE وتطبيع)، ومختبر |
| موصل Wazuh (`endpoint-module/wazuh-connector`) | المصادقة منفذة؛ جلب التنبيهات مخطط |
| موصل MISP (`intel-module/misp-connector`) | منفذ |
| API Gateway (`platform-core/api-gateway`) | منفذ (تخزين في الذاكرة)؛ يحتاج اختباراً على Docker |
| الذكاء الاصطناعي (`ai-module`) | خط أساس قائم على القواعد؛ النموذج المدرب مخطط |
| لوحة SOC (`frontend`) | هيكل أولي فقط |
| موصلات TheHive وCortex وCaldera وArkime وEveBox وVelociraptor وosquery | مخطط |

التفاصيل الكاملة في `docs/OWNERSHIP_AND_CONTRACTS.md` (البند 6).

## 🚀 التشغيل

1. انسخ `.env.example` إلى `.env` وغيّر كل القيم `CHANGE_ME`.
2. شغّل الاختبارات (لا تحتاج Docker): `make test`
3. شغّل الخدمات الموجودة: `make up`

`docker-compose.yml` يشغّل حالياً PostgreSQL وOpenSearch وAPI Gateway وخدمة الذكاء الاصطناعي. لا يُنشر أي منفذ قاعدة بيانات للمضيف، والـ API متاح على `127.0.0.1:8000` فقط.

## 🔐 الأمان

- الكتابة في الـ API تتطلب الترويسة `X-API-Token`، ولا تُفتح إذا لم يُضبط `API_TOKEN`.
- الإجراء الحساس لا يُنفَّذ إلا بعد موافقة محلل، ومرة واحدة فقط.
- سجل التدقيق وسلسلة الحيازة مقيدان بالإلحاق فقط.
- لا تُرفع ملفات `.env` أو المفاتيح أو عينات البرمجيات الخبيثة (انظر `.gitignore`).

## 👥 الفريق والملكية

راجع `docs/ENGINEERS_WEEKLY_ROADMAP.md` و`docs/OWNERSHIP_AND_CONTRACTS.md`.

## 🧪 الاختبارات

`make test` يشغّل اختبارات الوحدة لقواعد التوجيه والموافقة وسير العمل والفحص والعقود والموصلات وترتيب التطاير. اختبارات الـ API تُتخطى تلقائياً إذا لم تكن FastAPI مثبتة.

## 📄 الترخيص

GPLv3 (انظر `LICENSE` عند إضافته).
