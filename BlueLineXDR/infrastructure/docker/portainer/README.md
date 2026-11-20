# 🚢 دليل الربط: GitHub + Docker Compose + Portainer (BlueLineXDR)

هذا الدليل يطبّق خطة الفريق على هذا المستودع. الهدف:
- كل عضو يطوّر محلياً عبر `docker compose`.
- الخادم المشترك يسحب فرع `dev` تلقائياً ويعيد تشغيل الحاويات عبر Portainer GitOps.

---

## أولاً: إعداد المستودع (مالك المستودع)

1. **دعوة الفريق:** GitHub ← Settings ← Collaborators ← Add people.
2. **الفروع:** يجب وجود فرعين:
   - `main`: النسخة المستقرة النهائية.
   - `dev`: الفرع المشترك اليومي للدمج والتجربة.
   
   > ملاحظة: الوثائق الحالية في `docs/` و`infrastructure/ENGINEER_E1_*.md` تذكر الفرع `develop`. هذا الدليل يستخدم `dev` كما في الخطة. اختر اسماً واحداً وطبّقه في الوثائق كلها.
3. **الحماية:** فعّل Branch protection على `main` و`dev` (منع الدفع المباشر، وطلب PR).
4. **ملفات الأسرار:** `.gitignore` يستبعد `.env` والمفاتيح (`*.pem`, `*.key`, `*.p12`) تحقّق منه قبل كل دفع. `.env.example` هو القالب فقط، ولا يحتوي على قيم حقيقية.

## ثانياً: توليد مفتاح ربط GitHub (Fine-grained token)

1. GitHub ← Settings ← Developer settings ← Personal access tokens ← **Fine-grained tokens** ← Generate new token.
2. Repository access: **Only select repositories** ← اختر مستودع BlueLineXDR فقط.
3. Repository permissions: **Contents = Read-only** (ولا شيء غيرها).
4. انسخ الـ Token فوراً (لن يظهر مرة ثانية)، واحفظه في مكان آمن.

## ثالثاً: ربط المشروع بـ Portainer على الخادم

> يفترض هذا الخطوة أن Portainer CE مثبت ومتصل بالبيئة (Environment) المحلية للخادم. ملاحظة: خدمة Portainer غير موجودة في `docker-compose.yml` بعد، فإن كانت مُثبَّتة بشكل مستقل فلا حاجة لإضافتها إلى هذا المستودع.

1. Portainer ← **Stacks** ← **Add stack**.
2. **Name:** `blueline-xdr`
3. **Build method:** اختر **Repository**.
4. **Repository URL:** رابط المستودع الخاص، مثلاً `https://github.com/<owner>/BlueLineXDR`
5. **Repository reference:** `refs/heads/dev`
6. **Compose path:** `docker-compose.yml`
7. **Authentication:** فعّله، وأدخل:
   - Username: اسم مستخدم GitHub لمالك الـ Token.
   - Personal access token: الـ Token من الخطوة الثانية.
8. **Environment variables:** أضف المتغيرات التالية بقيمها الحقيقية (لا تُرفع إلى Git):

   | المتغير | الغرض |
   |---|---|
   | `DB_USER` | مستخدم PostgreSQL |
   | `DB_PASS` | كلمة مرور PostgreSQL (قوية) |
   | `DB_NAME` | اسم قاعدة البيانات |
   | `API_TOKEN` | رمز الكتابة في الـ API (ترويسة `X-API-Token`) |
   | `OPENSEARCH_ADMIN_PASS` | كلمة مرور مدير OpenSearch (قوية) |
   | `ALLOWED_ORIGINS` | أصول الواجهة المسموحة، مثل `http://localhost:5173` |

9. **Automatic updates:** فعّله، واختر **Polling** كل `5m` (أو Webhook).
10. اضغط **Deploy the stack**.

## رابعاً: حسابات الفريق في Portainer

- Users ← Add user ← لكل عضو حساب.
- الصلاحية: **Operator** أو **Helpdesk** على البيئة الخاصة بالمشروع. هذا يتيح متابعة الحاويات والسجلات دون حذف الإعدادات الأساسية.

---

## خامساً: دورة عمل كل عضو

### أول مرة على جهازك

```bash
git clone https://github.com/<owner>/BlueLineXDR.git
cd BlueLineXDR
git checkout dev
cp .env.example .env        # عدّل القيم CHANGE_ME
docker compose up -d --build
```

### عند بدء مهمة جديدة

```bash
git checkout dev
git pull origin dev
git checkout -b feature/<اسم-المهمة>
# ... التعديلات ...
docker compose up -d --build   # اختبرها محلياً
git add -A
git commit -m "وصف واضح للتغيير"
git push origin feature/<اسم-المهمة>
```

ثم افتح Pull Request من `feature/<اسم-المهمة>` إلى `dev`.

### كيف تصل التحديثات للآخرين

- **الخادم المشترك:** بعد دمج الـ PR في `dev` يسحب Portainer التغيير خلال دقائق ويعيد بناء الحاويات المتأثرة.
- **جهازك المحلي:** لاستكمال عمل زملائك:

```bash
git pull origin dev
docker compose up -d --build
```

---

## سادساً: تحقق سريع

```bash
docker compose ps                 # الحالة running
make test                         # اختبارات الوحدة (لا تحتاج Docker)
docker compose logs -f --tail=100 # السجلات
```

## ملاحظات مهمة قبل الاعتماد على الخادم المشترك

1. **الـ API مربوط بـ `127.0.0.1:8000` فقط** (في `docker-compose.yml`). هذا يعني أن زملاءك لن يصلوا إلى المعاينة المشتركة من أجهزتهم. لتفعيل المعاينة المشتركة يلزم قرار أمني (مثلاً بوابة عكسية مع TLS كما في خطة E1، أو تغيير الربط). لم يُغيَّر في هذا الدليل.
2. **OpenSearch بدون مصادقة** (`DISABLE_SECURITY_PLUGIN=true`) للمختبر فقط. فعّل الأمان قبل أي استخدام مشترك.
3. **الأسرار لا تُخزَّن في Git.** قيم `.env` تُدخل يدوياً في Portainer. أي تغيير فيها يتطلب تحديث الـ Stack يدوياً.
4. **الخدمات الأخرى** (Wazuh وSuricata وTheHive...) غير موجودة في `docker-compose.yml` بعد. تُضاف فقط عند وجود Dockerfile أو صورة رسمية محددة.
