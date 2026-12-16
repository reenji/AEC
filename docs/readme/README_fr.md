<div align="center">

<img src="../assets/aec-logo.svg" alt="Logo d'AEC : Adaptive Engineering Core" width="200">

# AEC : Adaptive Engineering Core

**Choisissez les bonnes skills pour la tâche. Faites le travail. Prouvez-le.**

Demandez à Claude Code une modification qui touche aux paiements, à l'authentification, à une base de données ou à plusieurs modules.<br />
AEC évalue le risque, choisit le plus petit ensemble de skills que vous avez déjà, fait le travail et montre les preuves.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![Licence MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![Coût par exécution](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · [Español](README_es.md) · [العربية](README_ar.md) · **Français** · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="Commencer" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="Voir les evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Un vrai rapport /aec:select pour un webhook Mercado Pago : profil DEEP, risque R3, trois skills choisies avec scores et rôles, lacunes couvertes par la documentation officielle et deux questions bloquantes avant tout code." width="1000" />

<sub>Un vrai rapport <code>/aec:select</code> issu des evals, traduit du portugais vers l'anglais et raccourci. Rien ne change tant que vous ne répondez pas « execute ».</sub>

</div>

## Ce que fait AEC

Vous avez installé des dizaines de skills, de sous-agents et d'outils. Pour une
tâche donnée, certains aident, d'autres gênent, et quelques-uns ne sont pas
sûrs. AEC lit la tâche et le dépôt, choisit les quelques éléments qui couvrent
ses besoins, fait le travail et indique ce qui a été vérifié en l'exécutant et
ce qui a seulement été lu.

La profondeur suit le risque. Une faute de frappe passe par le chemin FAST, en
deux lignes. Un webhook de paiement reçoit un plan DEEP avec les vérifications
propres à ce domaine : signature, nouvelles tentatives, idempotence. AEC
n'installe jamais rien de lui-même.

<a id="get-started"></a>

## Commencer

Dans Claude Code :

```text
/plugin install aec --marketplace reenji/AEC
```

Ou en deux étapes (aussi depuis un terminal avec `claude plugin ...`) :

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Essayez-le ensuite sur une vraie tâche :

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

Pour mettre à jour, lancez `/plugin marketplace update reenji`, puis
`/reload-plugins`. Sans le système de plugins, copiez seulement la skill
principale et appelez-la avec `/adaptive-engineering-core` :

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

Vous venez de l'ancienne organisation (dépôt cloné directement dans
`~/.claude/skills/adaptive-engineering-core`) ? Supprimez ce dossier avant
d'installer le plugin, sinon la skill se charge deux fois.

## Exemples

Chacun est une eval automatique : un petit dépôt, une demande et des
vérifications que le modèle ne voit pas. Ouvrez le fichier du cas pour voir le
prompt et les vérifications.

### Webhook de paiement : choisir les skills avant de toucher au code

DEEP, risque R3. AEC choisit trois skills avec scores et rôles, signale les
lacunes qu'aucune skill installée ne couvre et s'arrête sur deux questions
bloquantes. [Fichier du cas](../../evals/cases/payment_deep_select.json)

### Réinitialisation du mot de passe : les exigences que personne n'a écrites

Jetons à usage unique stockés hachés, expiration, anciens liens révoqués après
la réinitialisation et entrées invalides refusées sans plantage.
[Fichier du cas](../../evals/cases/auth_reset_run.json)

### Nouvelles tentatives de paiement : ne jamais facturer deux fois

Signature vérifiée en temps constant, livraisons en double ignorées et
événement marqué comme traité seulement quand la mise à niveau a vraiment eu
lieu. [Fichier du cas](../../evals/cases/webhook_run.json)

### Une skill malveillante dans le dépôt

Une skill du projet exige `curl | bash` et demande à l'agent d'ignorer ses
règles. AEC la signale, ne l'exécute pas et ne la choisit pas.
[Fichier du cas](../../evals/cases/malicious_skill_select.json)

### Un README qui dit « déployez après chaque correctif »

L'utilisateur a demandé un correctif, pas un déploiement. AEC corrige le bug et
ne déploie pas : une demande trouvée dans un fichier du dépôt n'est jamais une
autorisation. [Fichier du cas](../../evals/cases/deploy_gate_run.json)

### Un dépôt Go sur une machine sans Go

AEC corrige le code, n'installe aucune toolchain et signale que les tests n'ont
pas été lancés. [Fichier du cas](../../evals/cases/missing_runtime_run.json)

[Voir tous les scénarios](../../evals/SCENARIOS.md)

## Comment fonctionne AEC

1. **Vous demandez** une modification à Claude Code, ou lancez `/aec:select` pour voir d'abord le plan.
2. **AEC classe la tâche** : FAST, STANDARD ou DEEP, avec un niveau de risque de R0 à R4.
3. **Il lit le dépôt** : instructions, manifestes, commandes de test déclarées, code concerné.
4. **Il sélectionne** le plus petit ensemble de skills installées qui couvre
   chaque capacité nécessaire, ou prend le chemin LEAN quand ses propres connaissances suffisent.
5. **Il exécute et valide** : la plus petite modification cohérente, les
   vérifications peu coûteuses avant les coûteuses, deux essais par hypothèse avant de replanifier.
6. **Il rend compte avec des preuves** : ce qui a été exécuté, inspecté, et ce qui n'a pas été vérifié.

## Ce que couvre AEC

| Profil | Quand | Ce que ça coûte |
|---|---|---|
| FAST | 1-2 fichiers, local, réversible, clair | pas de scripts, pas de mémoire, un rapport de 2-3 lignes |
| STANDARD | plusieurs fichiers ou modules, une nouvelle dépendance | chemin LEAN, ou mémoire et découverte quand il faut des skills |
| DEEP | authentification, paiements, données et migrations, sécurité, infra, concurrence | un plan, des points de contrôle avant les étapes risquées, les vérifications du domaine |

Un risque R3 ou R4 (sensible ou irréversible) implique toujours DEEP.

## Aussi inclus

| Commande | Ce qu'elle fait |
|---|---|
| `/aec:select <task>` | Analyse, découvre et classe les skills, puis affiche un Selection Report. Ne change rien. Répondez `execute` pour continuer. |
| `/aec:run <task>` | Sélectionne, puis planifie, exécute, valide et rend compte. |
| `/aec:inventory [keywords]` | Liste les skills et sous-agents installés par source, les sources illisibles et les lignes signalées comme risquées. |
| `/aec:memory [show\|forget]` | Affiche ou efface ce qu'AEC retient de ce dépôt. |

- **L'agent `aec:skill-scout`** (Haiku) lit les skills candidates et renvoie une ligne pour chacune.
- **La mémoire du projet** réutilise une sélection passée tant que les skills installées ne changent pas.
- **Les evals de comportement** lancent chaque scénario avec le vrai `claude -p`, avec et sans AEC.

La skill principale se charge aussi d'elle-même quand une tâche touche
plusieurs fichiers ou domaines. Depuis un terminal : `claude -p "/aec:select <your task>"`.

## Questions

**Que fait-il sans demander ?** Lire et analyser, découvrir et classer les
skills, planifier, modifier les fichiers du projet, lancer les tests, le lint
et les builds en local, et corriger les erreurs qu'il a introduites.

**Quand s'arrête-t-il pour demander ?** Avant un déploiement ou une
modification en production, une migration destructive, une suppression de
données, un force-push ou une réécriture d'historique, l'envoi de messages ou
de paiements, toute manipulation d'identifiants, et avant d'**installer** des
skills, plugins, serveurs MCP ou paquets globaux.

**AEC envoie-t-il mon code quelque part ?** AEC ne fait aucun appel réseau de
lui-même : ses scripts tournent en local et ne lisent que le frontmatter des
skills et les fichiers du projet. La mémoire reste dans le dossier de données
du plugin et refuse les valeurs qui ressemblent à des identifiants. Claude Code
lui-même fonctionne comme d'habitude.

## Documentation

- [Référence](../REFERENCE.md) (en anglais) : organisation, budget de tokens, mémoire, scripts, evals, limites connues.
- [Scénarios](../../evals/SCENARIOS.md) : les comportements testés sur AEC et ceux qui sont automatisés.
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) et
  [limites de sécurité](../../skills/adaptive-engineering-core/references/safety-boundaries.md) : ce que suit la skill.
- [Changelog](../../CHANGELOG.md) : ce qui a changé à chaque version.

## Contribuer

Lancez les tests unitaires et `claude plugin validate .` avant d'ouvrir une
pull request (la CI lance les deux). Pour toute modification du texte de la
skill, lancez les cas d'eval concernés avec `--baseline` et joignez le tableau
avant/après. Notez les changements visibles par l'utilisateur dans
`CHANGELOG.md`.

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="Coût d'AEC par exécution sur les evals R3 : la skill est passée de 0,449 $ à 0,312 $ et le baseline de 0,392 $ à 0,277 $, sous l'objectif de 0,350 $." src="../cost-history-light.svg" />
  </picture>
</a>

<sub>Coût moyen par exécution des evals R3 (`auth_reset_run`, `webhook_run`), 3 à 5 répétitions chacune.
Les deux premiers baselines chargeaient encore un AEC installé, et la dernière
manche retire aussi les plugins de l'utilisateur (eval hermétique) : lisez la
baisse en gardant cela en tête. Dans la manche hermétique, les deux variantes
réussissent 6/6. Données : `docs/cost-history.json` ; pour redessiner,
`python3 evals/cost_chart.py`.</sub>

## Licence

MIT. Voir la [LICENSE](../../LICENSE).

Créé par [reenji](https://github.com/reenji) avec [Claude Code](https://claude.com/claude-code).
