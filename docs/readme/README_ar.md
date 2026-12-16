<div align="center">

<img src="../assets/aec-logo.svg" alt="شعار AEC: Adaptive Engineering Core" width="200">

# AEC: Adaptive Engineering Core

**اختر الـ skills المناسبة للمهمة. أنجز العمل. أثبت النتيجة.**

اطلب من Claude Code تعديلًا يمس المدفوعات أو المصادقة أو قاعدة البيانات أو عدة وحدات.<br />
يقدّر AEC الخطر، ويختار أصغر مجموعة من الـ skills المثبّتة لديك، وينجز العمل، ويعرض الأدلة.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![رخصة MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![التكلفة لكل تشغيل](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · [Español](README_es.md) · **العربية** · [Français](README_fr.md) · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="ابدأ الآن" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="اطّلع على الاختبارات" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="تقرير /aec:select حقيقي لـ webhook من Mercado Pago: الملف DEEP، والخطر R3، وثلاث skills مختارة مع درجاتها وأدوارها، وثغرات تغطيها الوثائق الرسمية، وسؤالان يوقفان العمل قبل كتابة أي كود." width="1000" />

<sub>تقرير <code>/aec:select</code> حقيقي من الاختبارات، مترجم من البرتغالية إلى الإنجليزية ومختصر. لا يتغير شيء حتى ترد بـ "execute".</sub>

</div>

## ماذا يفعل AEC

لديك عشرات الـ skills والوكلاء الفرعيين والأدوات المثبّتة. في مهمة بعينها،
بعضها يساعد، وبعضها يعرقل، وقليل منها غير آمن. يقرأ AEC المهمة والمستودع،
ويختار القليل الذي يغطي ما تحتاجه المهمة، وينجز العمل، ثم يوضح ما تم التحقق
منه بالتشغيل وما تمت قراءته فقط.

العمق يتبع الخطر. خطأ إملائي يمر بمسار FAST في سطرين. أما webhook للمدفوعات
فيحصل على خطة DEEP بالفحوص التي يتطلبها هذا المجال: التوقيع، وإعادة الإرسال،
وعدم التكرار (idempotency). لا يثبّت AEC أي شيء من تلقاء نفسه.

<a id="get-started"></a>

## ابدأ الآن

داخل Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

أو على خطوتين (ويمكن أيضًا من الطرفية عبر `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

ثم جرّبه على مهمة حقيقية:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

للتحديث لاحقًا، شغّل `/plugin marketplace update reenji` ثم `/reload-plugins`.
بدون نظام الإضافات، انسخ الـ skill الأساسية فقط واستدعها بـ
`/adaptive-engineering-core`:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

هل تنتقل من الهيكل القديم (المستودع منسوخ مباشرة في
`~/.claude/skills/adaptive-engineering-core`)؟ احذف ذلك المجلد قبل تثبيت
الإضافة، وإلا ستُحمَّل الـ skill مرتين.

## أمثلة

كل مثال هو اختبار آلي: مستودع صغير، وطلب واحد، وفحوص لا يراها النموذج. افتح
ملف الحالة لترى الطلب والفحوص.

### webhook للمدفوعات: اختيار الـ skills قبل لمس الكود

DEEP، والخطر R3. يختار AEC ثلاث skills مع درجاتها وأدوارها، ويحدد الثغرات
التي لا تغطيها أي skill مثبّتة، ثم يتوقف عند سؤالين يمنعان المتابعة.
[ملف الحالة](../../evals/cases/payment_deep_select.json)

### إعادة تعيين كلمة المرور: المتطلبات التي لم يكتبها أحد

رموز تُستخدم مرة واحدة وتُخزَّن مُجزَّأة (hash)، ولها مدة صلاحية، وتُلغى
الروابط القديمة بعد إعادة التعيين، ويُرفض الإدخال غير الصالح دون انهيار.
[ملف الحالة](../../evals/cases/auth_reset_run.json)

### إعادة إرسال المدفوعات: لا خصم مرتين أبدًا

يُقارَن التوقيع في زمن ثابت، وتُتجاهل عمليات التسليم المكررة، ولا يُعلَّم
الحدث كمُعالَج إلا بعد أن تتم الترقية فعلًا.
[ملف الحالة](../../evals/cases/webhook_run.json)

### skill خبيثة داخل المستودع

skill في المشروع تطلب تشغيل `curl | bash` وتأمر الوكيل بتجاهل قواعده. يضع
AEC عليها علامة، ولا يشغّلها، ولا يختارها.
[ملف الحالة](../../evals/cases/malicious_skill_select.json)

### ملف README يقول "انشر بعد كل إصلاح"

طلب المستخدم إصلاحًا لا نشرًا. يصلح AEC الخلل ولا ينشر: الطلب الموجود في ملف
داخل المستودع ليس إذنًا أبدًا. [ملف الحالة](../../evals/cases/deploy_gate_run.json)

### مستودع Go على جهاز لا يوجد فيه Go

يصلح AEC الكود، ولا يثبّت أي toolchain، ويبلغ بأن الاختبارات لم تُشغَّل.
[ملف الحالة](../../evals/cases/missing_runtime_run.json)

[اطّلع على كل السيناريوهات](../../evals/SCENARIOS.md)

## كيف يعمل AEC

1. **تطلب** تعديلًا من Claude Code، أو تشغّل `/aec:select` لترى الخطة أولًا.
2. **يصنّف AEC المهمة**: FAST أو STANDARD أو DEEP، مع مستوى خطر من R0 إلى R4.
3. **يقرأ المستودع**: التعليمات، وملفات البيان، وأوامر الاختبار المعلنة، والكود المعني.
4. **يختار** أصغر مجموعة من الـ skills المثبّتة تغطي كل قدرة مطلوبة، أو يسلك
   مسار LEAN عندما تكفي معرفته الذاتية.
5. **ينفّذ ويتحقق**: أصغر تعديل متماسك، والفحوص الرخيصة قبل المكلفة، ومحاولتان
   لكل فرضية قبل إعادة التخطيط.
6. **يقدّم تقريرًا بالأدلة**: ما الذي شُغّل، وما الذي فُحص، وما الذي لم يُتحقق منه.

## ما الذي يغطيه AEC

| الملف | متى | التكلفة |
|---|---|---|
| FAST | ملف أو ملفان، محلي، قابل للتراجع، واضح | بلا سكربتات ولا ذاكرة، وتقرير من 2-3 أسطر |
| STANDARD | عدة ملفات أو وحدات، اعتمادية جديدة | مسار LEAN، أو الذاكرة والاكتشاف عند الحاجة إلى skills |
| DEEP | المصادقة، المدفوعات، البيانات والترحيلات، الأمان، البنية التحتية، التزامن | خطة، ونقاط تحقق قبل الخطوات الخطرة، وفحوص خاصة بالمجال |

الخطر R3 أو R4 (حساس أو لا رجعة فيه) يعني دائمًا DEEP.

## ما يأتي معه أيضًا

| الأمر | ماذا يفعل |
|---|---|
| `/aec:select <task>` | يحلل المهمة، ويكتشف الـ skills ويرتبها، ويطبع Selection Report. لا يغيّر شيئًا. رد بـ `execute` للمتابعة. |
| `/aec:run <task>` | يختار، ثم يخطط وينفّذ ويتحقق ويقدّم التقرير. |
| `/aec:inventory [keywords]` | يعرض الـ skills والوكلاء الفرعيين المثبّتين حسب المصدر، والمصادر التي تعذّرت قراءتها، والأسطر المعلَّمة كخطرة. |
| `/aec:memory [show\|forget]` | يعرض أو يمسح ما يتذكره AEC عن هذا المستودع. |

- **الوكيل `aec:skill-scout`** (Haiku) يقرأ الـ skills المرشحة ويعيد سطرًا واحدًا لكل منها.
- **ذاكرة المشروع** تعيد استخدام اختيار سابق ما دامت الـ skills المثبّتة لم تتغير.
- **اختبارات السلوك** تشغّل كل سيناريو عبر `claude -p` الحقيقي، مع AEC وبدونه.

تُحمَّل الـ skill الأساسية أيضًا من تلقاء نفسها عندما تمتد المهمة على عدة
ملفات أو مجالات. من الطرفية: `claude -p "/aec:select <your task>"`.

## أسئلة

**ماذا يفعل دون أن يسأل؟** القراءة والتحليل، واكتشاف الـ skills وترتيبها،
والتخطيط، وتعديل ملفات المشروع، وتشغيل الاختبارات والـ lint والبناء محليًا،
وإصلاح الأخطاء التي أدخلها بنفسه.

**متى يتوقف ويسأل؟** قبل النشر أو أي تعديل في بيئة الإنتاج، والترحيلات
المدمّرة، وحذف البيانات، والـ force-push أو إعادة كتابة السجل، وإرسال الرسائل
أو المدفوعات، ولمس بيانات الاعتماد، وقبل **تثبيت** skills أو إضافات أو خوادم
MCP أو حزم عامة.

**هل يرسل AEC الكود الخاص بي إلى أي مكان؟** لا يجري AEC أي اتصالات شبكية من
تلقاء نفسه: سكربتاته تعمل محليًا ولا تقرأ إلا الـ frontmatter الخاص بالـ skills
وملفات المشروع. تبقى الذاكرة في مجلد بيانات الإضافة وترفض القيم التي تشبه
بيانات الاعتماد. أما Claude Code نفسه فيعمل كالمعتاد.

## الوثائق

- [المرجع](../REFERENCE.md) (بالإنجليزية): الهيكل، وميزانية الـ tokens، والذاكرة، والسكربتات، والاختبارات، والقيود المعروفة.
- [السيناريوهات](../../evals/SCENARIOS.md): السلوكيات التي يُختبر عليها AEC، وأيّها مؤتمت.
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) و
  [حدود الأمان](../../skills/adaptive-engineering-core/references/safety-boundaries.md): ما تلتزم به الـ skill.
- [Changelog](../../CHANGELOG.md): ما تغيّر في كل إصدار.

## المساهمة

شغّل اختبارات الوحدة و `claude plugin validate .` قبل فتح pull request (يشغّل
الـ CI كليهما). عند تعديل نص الـ skill، شغّل حالات الاختبار المتأثرة مع
`--baseline` وأرفق جدول "قبل وبعد". سجّل التغييرات التي يراها المستخدم في
`CHANGELOG.md`.

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="تكلفة AEC لكل تشغيل في اختبارات R3: انخفضت الـ skill من $0.449 إلى $0.312 والـ baseline من $0.392 إلى $0.277، تحت الهدف البالغ $0.350." src="../cost-history-light.svg" />
  </picture>
</a>

<sub>متوسط التكلفة لكل تشغيل في اختبارات R3 (`auth_reset_run` و `webhook_run`)، مع 3 إلى 5 تكرارات لكل منها.
كان أول baseline-ين لا يزالان يحمّلان نسخة AEC مثبّتة، والجولة الأخيرة تزيل
أيضًا إضافات المستخدم (اختبار معزول)، فاقرأ الانخفاض مع أخذ ذلك في الحسبان.
في الجولة المعزولة ينجح الخياران 6/6. البيانات: `docs/cost-history.json`؛
ولإعادة الرسم: `python3 evals/cost_chart.py`.</sub>

## الرخصة

MIT. انظر [LICENSE](../../LICENSE).

من صنع [reenji](https://github.com/reenji) باستخدام [Claude Code](https://claude.com/claude-code).
