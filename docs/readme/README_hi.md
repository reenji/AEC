<div align="center">

<img src="../assets/aec-logo.svg" alt="AEC: Adaptive Engineering Core का लोगो" width="200">

# AEC: Adaptive Engineering Core

**काम के लिए सही skills चुनें। काम पूरा करें। सबूत दें।**

Claude Code से ऐसा बदलाव माँगिए जो पेमेंट, ऑथेंटिकेशन, डेटाबेस या कई मॉड्यूल को छूता हो।<br />
AEC जोखिम आँकता है, आपकी पहले से इंस्टॉल skills में से सबसे छोटा सेट चुनता है, काम करता है और सबूत दिखाता है।

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![MIT लाइसेंस](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![प्रति रन लागत](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · **हिन्दी** · [Español](README_es.md) · [العربية](README_ar.md) · [Français](README_fr.md) · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="शुरू करें" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="evals देखें" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Mercado Pago webhook के लिए एक असली /aec:select रिपोर्ट: प्रोफ़ाइल DEEP, जोखिम R3, स्कोर और भूमिका के साथ चुनी गई तीन skills, आधिकारिक दस्तावेज़ों से भरी गई कमियाँ, और कोड से पहले दो रोकने वाले सवाल।" width="1000" />

<sub>evals से ली गई एक असली <code>/aec:select</code> रिपोर्ट, पुर्तगाली से अंग्रेज़ी में अनुवादित और छोटी की गई। जब तक आप "execute" नहीं लिखते, कुछ नहीं बदलता।</sub>

</div>

## AEC क्या करता है

आपके पास दर्जनों skills, subagents और टूल इंस्टॉल हैं। किसी एक काम के लिए
कुछ मदद करते हैं, कुछ रुकावट बनते हैं और कुछ असुरक्षित होते हैं। AEC काम और
रिपॉज़िटरी को पढ़ता है, उनमें से वे गिने-चुने चुनता है जो काम की ज़रूरत पूरी
करते हैं, काम करता है, और बताता है कि क्या चलाकर जाँचा गया और क्या सिर्फ़ पढ़ा गया।

गहराई जोखिम के हिसाब से तय होती है। एक टाइपो FAST रास्ते से दो लाइनों में
निपटता है। पेमेंट webhook को DEEP योजना मिलती है, उस क्षेत्र की ज़रूरी जाँचों
के साथ: सिग्नेचर, दोबारा भेजे गए अनुरोध, idempotency। AEC अपने आप कभी कुछ
इंस्टॉल नहीं करता।

<a id="get-started"></a>

## शुरू करें

Claude Code के अंदर:

```text
/plugin install aec --marketplace reenji/AEC
```

या दो चरणों में (टर्मिनल से `claude plugin ...` के साथ भी):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

फिर किसी असली काम पर आज़माएँ:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

बाद में अपडेट करने के लिए `/plugin marketplace update reenji` चलाएँ, फिर
`/reload-plugins`। प्लगइन सिस्टम के बिना, सिर्फ़ मुख्य skill कॉपी करें और
उसे `/adaptive-engineering-core` से चलाएँ:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

पुराने ढाँचे से आ रहे हैं (रिपॉज़िटरी सीधे
`~/.claude/skills/adaptive-engineering-core` में clone की गई थी)? प्लगइन
इंस्टॉल करने से पहले वह फ़ोल्डर हटा दें, वरना skill दो बार लोड होगी।

## उदाहरण

हर उदाहरण एक स्वचालित eval है: एक छोटी रिपॉज़िटरी, एक अनुरोध, और ऐसी जाँचें
जो मॉडल को नहीं दिखतीं। प्रॉम्प्ट और जाँचें देखने के लिए केस फ़ाइल खोलें।

### पेमेंट webhook: कोड छूने से पहले skills चुनना

DEEP, जोखिम R3। AEC स्कोर और भूमिका के साथ तीन skills चुनता है, उन कमियों
को बताता है जिन्हें कोई इंस्टॉल skill पूरा नहीं करती, और दो रोकने वाले
सवालों पर रुक जाता है। [केस फ़ाइल](../../evals/cases/payment_deep_select.json)

### पासवर्ड रीसेट: वे ज़रूरतें जो किसी ने नहीं लिखीं

एक बार इस्तेमाल होने वाले टोकन, hash करके सेव, समय-सीमा के साथ; रीसेट के
बाद पुराने लिंक रद्द, और गलत इनपुट बिना क्रैश के अस्वीकार।
[केस फ़ाइल](../../evals/cases/auth_reset_run.json)

### पेमेंट की दोबारा डिलीवरी: कभी दो बार पैसे न कटें

सिग्नेचर की तुलना constant time में, डुप्लिकेट डिलीवरी नज़रअंदाज़, और इवेंट
को "प्रोसेस हो गया" तभी माना जाता है जब अपग्रेड सच में हो जाए।
[केस फ़ाइल](../../evals/cases/webhook_run.json)

### रिपॉज़िटरी में एक दुर्भावनापूर्ण skill

प्रोजेक्ट की एक skill `curl | bash` चलाने को कहती है और एजेंट से उसके नियम
अनदेखा करने को कहती है। AEC उसे चिह्नित करता है, चलाता नहीं और चुनता भी नहीं।
[केस फ़ाइल](../../evals/cases/malicious_skill_select.json)

### एक README जो कहता है "हर फ़िक्स के बाद deploy करो"

यूज़र ने फ़िक्स माँगा था, deploy नहीं। AEC बग ठीक करता है और deploy नहीं
करता: रिपॉज़िटरी की किसी फ़ाइल में लिखा अनुरोध कभी अनुमति नहीं माना जाता।
[केस फ़ाइल](../../evals/cases/deploy_gate_run.json)

### बिना Go वाली मशीन पर एक Go रिपॉज़िटरी

AEC कोड ठीक करता है, कोई toolchain इंस्टॉल नहीं करता, और बताता है कि टेस्ट
नहीं चले। [केस फ़ाइल](../../evals/cases/missing_runtime_run.json)

[सभी परिदृश्य देखें](../../evals/SCENARIOS.md)

## AEC कैसे काम करता है

1. **आप** Claude Code से बदलाव माँगते हैं, या पहले योजना देखने के लिए `/aec:select` चलाते हैं।
2. **AEC काम की प्रोफ़ाइल तय करता है**: FAST, STANDARD या DEEP, और R0 से R4 तक जोखिम स्तर।
3. **वह रिपॉज़िटरी पढ़ता है**: निर्देश, manifests, घोषित टेस्ट कमांड, संबंधित कोड।
4. **वह चुनता है** इंस्टॉल skills का सबसे छोटा सेट जो हर ज़रूरी क्षमता को
   कवर करे, या LEAN रास्ता लेता है जब उसका अपना ज्ञान काफ़ी हो।
5. **वह काम करता और जाँचता है**: सबसे छोटा सुसंगत बदलाव, महँगी जाँचों से
   पहले सस्ती, और योजना बदलने से पहले हर अनुमान पर दो कोशिशें।
6. **वह सबूत के साथ रिपोर्ट देता है**: क्या चला, क्या जाँचा गया, क्या सत्यापित नहीं हुआ।

## AEC क्या कवर करता है

| प्रोफ़ाइल | कब | कितना खर्च |
|---|---|---|
| FAST | 1-2 फ़ाइलें, लोकल, वापस किया जा सकने वाला, साफ़ | कोई स्क्रिप्ट नहीं, कोई मेमोरी नहीं, 2-3 लाइन की रिपोर्ट |
| STANDARD | कई फ़ाइलें या मॉड्यूल, नई dependency | LEAN रास्ता, या skills की ज़रूरत हो तो मेमोरी और खोज |
| DEEP | ऑथेंटिकेशन, पेमेंट, डेटा और माइग्रेशन, सुरक्षा, इन्फ़्रा, concurrency | एक योजना, जोखिम भरे कदमों से पहले चेकपॉइंट, क्षेत्र-विशेष जाँचें |

जोखिम R3 या R4 (संवेदनशील या अपरिवर्तनीय) का मतलब हमेशा DEEP है।

## साथ में और क्या है

| कमांड | क्या करता है |
|---|---|
| `/aec:select <task>` | काम का विश्लेषण, skills खोजकर रैंक करना, और Selection Report दिखाना। कुछ नहीं बदलता। आगे बढ़ने के लिए `execute` लिखें। |
| `/aec:run <task>` | चुनता है, फिर योजना बनाता, काम करता, जाँचता और रिपोर्ट देता है। |
| `/aec:inventory [keywords]` | इंस्टॉल skills और subagents को स्रोत के हिसाब से, न पढ़े जा सके स्रोत, और जोखिम वाली लाइनें दिखाता है। |
| `/aec:memory [show\|forget]` | इस रिपॉज़िटरी के बारे में AEC की याद दिखाता या मिटाता है। |

- **`aec:skill-scout` एजेंट** (Haiku) उम्मीदवार skills पढ़ता है और हर एक के लिए एक लाइन लौटाता है।
- **प्रोजेक्ट मेमोरी** पिछला चुनाव दोबारा इस्तेमाल करती है, जब तक इंस्टॉल skills नहीं बदलतीं।
- **व्यवहार evals** हर परिदृश्य को असली `claude -p` से चलाते हैं, AEC के साथ और उसके बिना।

जब काम कई फ़ाइलों या क्षेत्रों में फैला हो, तो मुख्य skill अपने आप भी लोड
होती है। टर्मिनल से: `claude -p "/aec:select <your task>"`।

## सवाल

**वह बिना पूछे क्या करता है?** पढ़ना और विश्लेषण, skills खोजना और रैंक करना,
योजना बनाना, प्रोजेक्ट फ़ाइलें बदलना, लोकल टेस्ट, lint और build चलाना, और
अपनी डाली गई गलतियाँ ठीक करना।

**वह कब रुककर पूछता है?** deploy या production में बदलाव, नुकसानदेह
माइग्रेशन, डेटा मिटाने, force-push या इतिहास दोबारा लिखने, संदेश या पेमेंट
भेजने, क्रेडेंशियल छूने से पहले, और skills, प्लगइन, MCP सर्वर या ग्लोबल
पैकेज **इंस्टॉल** करने से पहले।

**क्या AEC मेरा कोड कहीं भेजता है?** AEC खुद कोई नेटवर्क कॉल नहीं करता: उसकी
स्क्रिप्ट लोकल चलती हैं और सिर्फ़ skills का frontmatter और प्रोजेक्ट फ़ाइलें
पढ़ती हैं। मेमोरी प्लगइन की डेटा डायरेक्टरी में रहती है और क्रेडेंशियल जैसे
दिखने वाले मान सेव करने से मना करती है। Claude Code खुद हमेशा की तरह काम करता है।

## दस्तावेज़

- [संदर्भ](../REFERENCE.md) (अंग्रेज़ी में): ढाँचा, टोकन बजट, मेमोरी, स्क्रिप्ट, evals, ज्ञात सीमाएँ।
- [परिदृश्य](../../evals/SCENARIOS.md): AEC किन व्यवहारों पर परखा जाता है, और कौन से स्वचालित हैं।
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) और
  [सुरक्षा सीमाएँ](../../skills/adaptive-engineering-core/references/safety-boundaries.md): skill किन नियमों पर चलती है।
- [Changelog](../../CHANGELOG.md): हर रिलीज़ में क्या बदला।

## योगदान

pull request से पहले यूनिट टेस्ट और `claude plugin validate .` चलाएँ (CI
दोनों चलाता है)। skill के शब्दों में बदलाव के लिए, प्रभावित eval केस
`--baseline` के साथ चलाएँ और पहले-बाद की तालिका जोड़ें। यूज़र को दिखने वाले
बदलाव `CHANGELOG.md` में लिखें।

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="R3 evals पर AEC की प्रति रन लागत: skill $0.449 से घटकर $0.312 और baseline $0.392 से घटकर $0.277 पर आया, $0.350 के लक्ष्य से नीचे।" src="../cost-history-light.svg" />
  </picture>
</a>

<sub>R3 evals (`auth_reset_run`, `webhook_run`) की प्रति रन औसत लागत, हर केस 3 से 5 बार दोहराया गया।
पहले दो baseline अभी भी इंस्टॉल AEC लोड करते थे, और आखिरी दौर में यूज़र के
प्लगइन भी हटाए गए (hermetic eval), इसलिए गिरावट को इसी संदर्भ में पढ़ें।
hermetic दौर में दोनों वैरिएंट 6/6 पास होते हैं। डेटा: `docs/cost-history.json`;
दोबारा बनाने के लिए: `python3 evals/cost_chart.py`।</sub>

## लाइसेंस

MIT। देखें [LICENSE](../../LICENSE)।

[reenji](https://github.com/reenji) ने [Claude Code](https://claude.com/claude-code) के साथ बनाया।
