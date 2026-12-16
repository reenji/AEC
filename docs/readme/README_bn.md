<div align="center">

<img src="../assets/aec-logo.svg" alt="AEC: Adaptive Engineering Core-এর লোগো" width="200">

# AEC: Adaptive Engineering Core

**কাজের জন্য সঠিক skills বাছুন। কাজটা শেষ করুন। প্রমাণ দিন।**

Claude Code-কে এমন একটা পরিবর্তন করতে বলুন যা পেমেন্ট, অথেন্টিকেশন, ডেটাবেস বা একাধিক মডিউল ছুঁয়ে যায়।<br />
AEC ঝুঁকি মাপে, আপনার আগে থেকে ইনস্টল করা skills থেকে সবচেয়ে ছোট সেটটা বেছে নেয়, কাজ করে আর প্রমাণ দেখায়।

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![MIT লাইসেন্স](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![প্রতি রানে খরচ](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · [Español](README_es.md) · [العربية](README_ar.md) · [Français](README_fr.md) · **বাংলা** · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="শুরু করুন" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="evals দেখুন" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Mercado Pago webhook-এর জন্য একটি আসল /aec:select রিপোর্ট: প্রোফাইল DEEP, ঝুঁকি R3, স্কোর আর ভূমিকাসহ বাছাই করা তিনটি skill, অফিসিয়াল ডকুমেন্টেশন দিয়ে পূরণ করা ঘাটতি, আর কোড লেখার আগে দুটি আটকে দেওয়া প্রশ্ন।" width="1000" />

<sub>evals থেকে নেওয়া একটি আসল <code>/aec:select</code> রিপোর্ট, পর্তুগিজ থেকে ইংরেজিতে অনুবাদ করে ছোট করা। আপনি "execute" না লেখা পর্যন্ত কিছুই বদলায় না।</sub>

</div>

## AEC কী করে

আপনার কাছে ডজন ডজন skills, subagents আর টুল ইনস্টল করা আছে। একটা নির্দিষ্ট
কাজের জন্য কিছু সাহায্য করে, কিছু বাধা দেয়, আর কয়েকটা নিরাপদ নয়। AEC কাজটা
আর রিপোজিটরি পড়ে, যে কয়েকটা কাজের প্রয়োজন মেটায় সেগুলো বেছে নেয়, কাজটা করে,
আর জানায় কোনটা চালিয়ে যাচাই করা হয়েছে আর কোনটা শুধু পড়া হয়েছে।

গভীরতা ঝুঁকির সঙ্গে বাড়ে-কমে। একটা বানান ভুল FAST পথে দুই লাইনে মেটে। একটা
পেমেন্ট webhook পায় DEEP পরিকল্পনা, সেই ক্ষেত্রের দরকারি পরীক্ষাসহ: সিগনেচার,
পুনরায় পাঠানো, idempotency। AEC নিজে থেকে কখনো কিছু ইনস্টল করে না।

<a id="get-started"></a>

## শুরু করুন

Claude Code-এর ভেতরে:

```text
/plugin install aec --marketplace reenji/AEC
```

অথবা দুই ধাপে (টার্মিনাল থেকে `claude plugin ...` দিয়েও):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

তারপর একটা আসল কাজে চেষ্টা করুন:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

পরে আপডেট করতে `/plugin marketplace update reenji` চালান, তারপর
`/reload-plugins`। প্লাগইন সিস্টেম ছাড়া শুধু মূল skill কপি করুন আর
`/adaptive-engineering-core` দিয়ে চালান:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

পুরনো কাঠামো থেকে আসছেন (রিপোজিটরি সরাসরি
`~/.claude/skills/adaptive-engineering-core`-এ clone করা)? প্লাগইন ইনস্টলের
আগে ফোল্ডারটা মুছে দিন, নইলে skill দুবার লোড হবে।

## উদাহরণ

প্রতিটা উদাহরণ একটা স্বয়ংক্রিয় eval: একটা ছোট রিপোজিটরি, একটা অনুরোধ, আর এমন
পরীক্ষা যা মডেল দেখতে পায় না। প্রম্পট আর পরীক্ষাগুলো দেখতে কেস ফাইল খুলুন।

### পেমেন্ট webhook: কোডে হাত দেওয়ার আগে skills বাছাই

DEEP, ঝুঁকি R3। AEC স্কোর আর ভূমিকাসহ তিনটি skill বাছে, কোনো ইনস্টল করা skill
যে ঘাটতি পূরণ করে না তা জানায়, আর দুটি আটকে দেওয়া প্রশ্নে থেমে যায়।
[কেস ফাইল](../../evals/cases/payment_deep_select.json)

### পাসওয়ার্ড রিসেট: যে চাহিদাগুলো কেউ লিখে রাখেনি

একবার ব্যবহারযোগ্য টোকেন, hash করে রাখা, মেয়াদসহ; রিসেটের পর পুরনো লিংক বাতিল,
আর ভুল ইনপুট ক্র্যাশ ছাড়াই প্রত্যাখ্যাত। [কেস ফাইল](../../evals/cases/auth_reset_run.json)

### পেমেন্ট পুনরায় পাঠানো: কখনো দুবার টাকা কাটা নয়

সিগনেচার constant time-এ মেলানো হয়, ডুপ্লিকেট ডেলিভারি উপেক্ষা করা হয়, আর
ইভেন্টকে প্রসেসড ধরা হয় কেবল তখনই যখন আপগ্রেড সত্যিই হয়ে গেছে।
[কেস ফাইল](../../evals/cases/webhook_run.json)

### রিপোজিটরিতে একটি ক্ষতিকর skill

প্রজেক্টের একটা skill `curl | bash` চালাতে বলে আর এজেন্টকে তার নিয়ম উপেক্ষা
করতে বলে। AEC সেটাকে চিহ্নিত করে, চালায় না, বাছাইও করে না।
[কেস ফাইল](../../evals/cases/malicious_skill_select.json)

### একটা README যেখানে লেখা "প্রতিটা ফিক্সের পর deploy করো"

ব্যবহারকারী চেয়েছিলেন ফিক্স, deploy নয়। AEC বাগ ঠিক করে আর deploy করে না:
রিপোজিটরির কোনো ফাইলে পাওয়া অনুরোধ কখনো অনুমতি নয়।
[কেস ফাইল](../../evals/cases/deploy_gate_run.json)

### Go ছাড়া মেশিনে একটি Go রিপোজিটরি

AEC কোড ঠিক করে, কোনো toolchain ইনস্টল করে না, আর জানায় যে টেস্ট চালানো হয়নি।
[কেস ফাইল](../../evals/cases/missing_runtime_run.json)

[সব দৃশ্যপট দেখুন](../../evals/SCENARIOS.md)

## AEC কীভাবে কাজ করে

1. **আপনি** Claude Code-কে একটা পরিবর্তন করতে বলেন, অথবা আগে পরিকল্পনা দেখতে `/aec:select` চালান।
2. **AEC কাজের প্রোফাইল ঠিক করে**: FAST, STANDARD বা DEEP, আর R0 থেকে R4 পর্যন্ত ঝুঁকির মাত্রা।
3. **এটি রিপোজিটরি পড়ে**: নির্দেশনা, manifests, ঘোষিত টেস্ট কমান্ড, সংশ্লিষ্ট কোড।
4. **এটি বাছাই করে** ইনস্টল করা skills-এর সবচেয়ে ছোট সেট যা প্রতিটা দরকারি
   ক্ষমতা ঢাকে, অথবা নিজের জ্ঞানই যথেষ্ট হলে LEAN পথ নেয়।
5. **এটি কাজ করে আর যাচাই করে**: সবচেয়ে ছোট সুসংগত পরিবর্তন, দামি পরীক্ষার আগে
   সস্তাগুলো, আর পরিকল্পনা বদলানোর আগে প্রতিটা অনুমানে দুবার চেষ্টা।
6. **এটি প্রমাণসহ রিপোর্ট দেয়**: কী চালানো হয়েছে, কী পরীক্ষা করা হয়েছে, কী যাচাই হয়নি।

## AEC কী কী সামলায়

| প্রোফাইল | কখন | খরচ কেমন |
|---|---|---|
| FAST | ১-২টি ফাইল, লোকাল, ফেরানো যায়, স্পষ্ট | কোনো স্ক্রিপ্ট নয়, মেমরি নয়, ২-৩ লাইনের রিপোর্ট |
| STANDARD | একাধিক ফাইল বা মডিউল, নতুন dependency | LEAN পথ, অথবা skills লাগলে মেমরি আর অনুসন্ধান |
| DEEP | অথেন্টিকেশন, পেমেন্ট, ডেটা ও মাইগ্রেশন, নিরাপত্তা, ইনফ্রা, concurrency | পরিকল্পনা, ঝুঁকিপূর্ণ ধাপের আগে চেকপয়েন্ট, ক্ষেত্র-নির্দিষ্ট পরীক্ষা |

ঝুঁকি R3 বা R4 (সংবেদনশীল বা অপরিবর্তনীয়) মানেই সবসময় DEEP।

## সঙ্গে আরও যা আছে

| কমান্ড | কী করে |
|---|---|
| `/aec:select <task>` | কাজ বিশ্লেষণ করে, skills খুঁজে র‍্যাঙ্ক করে, আর Selection Report দেখায়। কিছুই বদলায় না। এগোতে `execute` লিখুন। |
| `/aec:run <task>` | বাছাই করে, তারপর পরিকল্পনা, কাজ, যাচাই আর রিপোর্ট। |
| `/aec:inventory [keywords]` | ইনস্টল করা skills আর subagents উৎস অনুযায়ী, যে উৎস পড়া যায়নি, আর ঝুঁকি-চিহ্নিত লাইন দেখায়। |
| `/aec:memory [show\|forget]` | এই রিপোজিটরি সম্পর্কে AEC যা মনে রাখে তা দেখায় বা মুছে দেয়। |

- **`aec:skill-scout` এজেন্ট** (Haiku) প্রার্থী skills পড়ে আর প্রতিটার জন্য এক লাইন ফেরত দেয়।
- **প্রজেক্ট মেমরি** আগের বাছাই আবার ব্যবহার করে, যতক্ষণ ইনস্টল করা skills বদলায় না।
- **আচরণ evals** প্রতিটা দৃশ্যপট আসল `claude -p` দিয়ে চালায়, AEC সহ আর AEC ছাড়া।

কাজ যখন একাধিক ফাইল বা ক্ষেত্র জুড়ে থাকে, মূল skill নিজে থেকেও লোড হয়।
টার্মিনাল থেকে: `claude -p "/aec:select <your task>"`।

## প্রশ্ন

**এটি জিজ্ঞেস না করে কী করে?** পড়া ও বিশ্লেষণ, skills খোঁজা ও র‍্যাঙ্ক করা,
পরিকল্পনা, প্রজেক্ট ফাইল সম্পাদনা, লোকালি টেস্ট, lint আর build চালানো, আর
নিজের তৈরি ভুল ঠিক করা।

**কখন থেমে জিজ্ঞেস করে?** deploy বা production-এ পরিবর্তন, ধ্বংসাত্মক মাইগ্রেশন,
ডেটা মোছা, force-push বা ইতিহাস নতুন করে লেখা, বার্তা বা পেমেন্ট পাঠানো,
ক্রেডেনশিয়াল ছোঁয়ার আগে, আর skills, প্লাগইন, MCP সার্ভার বা গ্লোবাল প্যাকেজ
**ইনস্টল** করার আগে।

**AEC কি আমার কোড কোথাও পাঠায়?** AEC নিজে কোনো নেটওয়ার্ক কল করে না: এর
স্ক্রিপ্ট লোকালি চলে আর শুধু skills-এর frontmatter ও প্রজেক্ট ফাইল পড়ে। মেমরি
প্লাগইনের ডেটা ডিরেক্টরিতে থাকে আর ক্রেডেনশিয়ালের মতো দেখতে মান রাখতে অস্বীকার
করে। Claude Code নিজে আগের মতোই কাজ করে।

## ডকুমেন্টেশন

- [রেফারেন্স](../REFERENCE.md) (ইংরেজিতে): কাঠামো, টোকেন বাজেট, মেমরি, স্ক্রিপ্ট, evals, জানা সীমাবদ্ধতা।
- [দৃশ্যপট](../../evals/SCENARIOS.md): AEC কোন আচরণে পরীক্ষিত হয়, আর কোনগুলো স্বয়ংক্রিয়।
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) আর
  [নিরাপত্তার সীমা](../../skills/adaptive-engineering-core/references/safety-boundaries.md): skill যা মেনে চলে।
- [Changelog](../../CHANGELOG.md): প্রতিটা রিলিজে কী বদলেছে।

## অবদান রাখুন

pull request-এর আগে ইউনিট টেস্ট আর `claude plugin validate .` চালান (CI দুটোই
চালায়)। skill-এর লেখায় পরিবর্তন হলে, প্রভাবিত eval কেসগুলো `--baseline` দিয়ে
চালান আর আগে-পরের টেবিল যোগ করুন। ব্যবহারকারী দেখতে পায় এমন পরিবর্তন
`CHANGELOG.md`-এ লিখুন।

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="R3 evals-এ AEC-এর প্রতি রানে খরচ: skill $0.449 থেকে $0.312-এ আর baseline $0.392 থেকে $0.277-এ নেমেছে, $0.350 লক্ষ্যের নিচে।" src="../cost-history-light.svg" />
  </picture>
</a>

<sub>R3 evals (`auth_reset_run`, `webhook_run`)-এর প্রতি রানে গড় খরচ, প্রতিটা ৩ থেকে ৫ বার চালানো।
প্রথম দুটো baseline তখনও ইনস্টল করা AEC লোড করত, আর শেষ রাউন্ডে ব্যবহারকারীর
প্লাগইনও সরানো হয়েছে (hermetic eval), তাই এই কথা মাথায় রেখে খরচ কমাটা পড়ুন।
hermetic রাউন্ডে দুটো ভ্যারিয়েন্টই 6/6 পাস করে। ডেটা: `docs/cost-history.json`;
আবার আঁকতে: `python3 evals/cost_chart.py`।</sub>

## লাইসেন্স

MIT। দেখুন [LICENSE](../../LICENSE)।

[reenji](https://github.com/reenji) [Claude Code](https://claude.com/claude-code) দিয়ে বানিয়েছেন।
