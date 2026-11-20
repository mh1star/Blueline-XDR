# 📋 مهام المهندسين — BlueLineXDR

كل ملف هنا يحتوي على الدليل الأسبوعي التفصيلي لمهندس واحد. النسخ مأخوذة من ملفات `ENGINEER_E*_TASKS.md` في وحداتها.

| الملف | المهندس | الوحدة | الملفات المسؤول عنها |
|---|---|---|---|
| [E1_TASKS.md](E1_TASKS.md) | شهاب الدين | البنية التحتية وقيادة المشروع | `infrastructure/`، `docker-compose.yml`، `.env.example`، `Makefile`، `.gitignore`، `schema.sql` |
| [E2_TASKS.md](E2_TASKS.md) | المهندس الثاني | Endpoint | `endpoint-module/` |
| [E3_TASKS.md](E3_TASKS.md) | المهندس الثالث | Network | `network-module/` |
| [E4_TASKS.md](E4_TASKS.md) | المهندس الرابع | Forensics | `forensics-module/` |
| [E5_TASKS.md](E5_TASKS.md) | المهندس الخامس | Automation | `automation-module/` |
| [E6_TASKS.md](E6_TASKS.md) | المهندس السادس | Intel | `intel-module/` |
| [E7_TASKS.md](E7_TASKS.md) | المهندس السابع | AI | `ai-module/` |

> قواعد عامة: كل تغيير يكون عبر فرع `feature/<engineer>-<task>` ثم PR إلى `dev`، ولا يُدفع شيء مباشرة إلى `main` أو `dev`.
