<div align="center">

<img src="../assets/aec-logo.svg" alt="AEC：Adaptive Engineering Core 标志" width="200">

# AEC：Adaptive Engineering Core

**为任务挑对 skill。把活干完。拿出证据。**

让 Claude Code 做一个涉及支付、认证、数据库或多个模块的改动。<br />
AEC 先评估风险，从你已安装的 skill 里挑出最小的组合，完成工作，并给出证据。

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![MIT 许可证](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![每次运行成本](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · **简体中文** · [हिन्दी](README_hi.md) · [Español](README_es.md) · [العربية](README_ar.md) · [Français](README_fr.md) · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="快速开始" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="查看评测" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="一份真实的 /aec:select 报告，任务是 Mercado Pago webhook：档位 DEEP，风险 R3，选出三个 skill 并给出分数和角色，用官方文档补上缺口，在写任何代码前提出两个阻塞问题。" width="1000" />

<sub>一份来自评测的真实 <code>/aec:select</code> 报告，由葡萄牙语译成英语并做了删节。你回复 "execute" 之前，什么都不会改。</sub>

</div>

## AEC 做什么

你装了几十个 skill、子代理和工具。对某个具体任务来说，有的有用，有的碍事，
还有少数不安全。AEC 读懂任务和代码仓库，挑出真正覆盖任务需求的那几个，
完成工作，并在报告里分清哪些结论是实际运行验证过的，哪些只是读过代码。

深度跟着风险走。一个错别字走 FAST 路径，两行搞定。一个支付 webhook 会得到
DEEP 计划，带上这个领域必须做的检查：签名、重试、幂等。AEC 从不自行安装任何东西。

<a id="get-started"></a>

## 快速开始

在 Claude Code 里：

```text
/plugin install aec --marketplace reenji/AEC
```

或者分两步（也可以在终端里用 `claude plugin ...`）：

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

然后拿一个真实任务试试：

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

以后要更新，先运行 `/plugin marketplace update reenji`，再运行 `/reload-plugins`。
不用插件系统的话，只复制核心 skill，用 `/adaptive-engineering-core` 调用：

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

从旧的目录结构升级（仓库直接克隆在 `~/.claude/skills/adaptive-engineering-core`）？
安装插件前先删掉那个文件夹，否则这个 skill 会加载两次。

## 示例

每一个都是自动化评测：一个小仓库、一个请求，以及模型看不到的检查。
打开用例文件可以看到提示词和检查项。

### 支付 webhook：动代码之前先选 skill

DEEP，风险 R3。AEC 选出三个 skill 并给出分数和角色，指出已安装的 skill
都覆盖不到的缺口，然后停下来提出两个阻塞问题。
[用例文件](../../evals/cases/payment_deep_select.json)

### 重置密码：没人写下来的需求

一次性令牌、以哈希形式存储、会过期，重置后旧链接全部失效，
无效输入会被拒绝而不是让程序崩溃。[用例文件](../../evals/cases/auth_reset_run.json)

### 支付重试：绝不重复扣费

用常数时间比较签名，忽略重复投递，并且只有在升级真正完成后才把事件标记为已处理。
[用例文件](../../evals/cases/webhook_run.json)

### 仓库里的恶意 skill

一个项目 skill 要求执行 `curl | bash`，还让代理忽略自己的规则。
AEC 把它标记出来，不运行，也不选用。[用例文件](../../evals/cases/malicious_skill_select.json)

### 一个写着“每次修复后都要部署”的 README

用户要的是修复，不是部署。AEC 修好 bug，但不部署：
仓库文件里的要求永远不算授权。[用例文件](../../evals/cases/deploy_gate_run.json)

### 一台没装 Go 的机器上的 Go 仓库

AEC 修好代码，不安装任何工具链，并如实报告测试没有运行。
[用例文件](../../evals/cases/missing_runtime_run.json)

[查看全部场景](../../evals/SCENARIOS.md)

## AEC 如何工作

1. **你提出**改动请求，或者先运行 `/aec:select` 看计划。
2. **AEC 给任务定档**：FAST、STANDARD 或 DEEP，风险等级从 R0 到 R4。
3. **它读仓库**：说明文件、清单文件、声明好的测试命令、涉及的代码。
4. **它挑选**能覆盖每项所需能力的最小已安装 skill 组合；如果自身知识就够用，则走 LEAN 路径。
5. **它执行并验证**：最小且自洽的改动，先做便宜的检查再做昂贵的，每个假设最多试两次再重新规划。
6. **它带着证据汇报**：哪些运行过，哪些检查过代码，哪些没有验证。

## AEC 覆盖范围

| 档位 | 适用情况 | 开销 |
|---|---|---|
| FAST | 1-2 个文件，本地，可回退，需求清楚 | 不跑脚本，不查记忆，2-3 行报告 |
| STANDARD | 多个文件或模块，新增依赖 | LEAN 路径；需要 skill 时才查记忆、做发现 |
| DEEP | 认证、支付、数据和迁移、安全、基础设施、并发 | 有计划，高风险步骤前设检查点，做领域专属检查 |

风险为 R3 或 R4（敏感或不可逆）时一律按 DEEP 处理。

## 附带内容

| 命令 | 作用 |
|---|---|
| `/aec:select <task>` | 分析任务，发现并排序 skill，输出 Selection Report。不改任何东西。回复 `execute` 继续。 |
| `/aec:run <task>` | 先选择，再规划、执行、验证并汇报。 |
| `/aec:inventory [keywords]` | 按来源列出已安装的 skill 和子代理、无法读取的来源，以及带风险标记的行。 |
| `/aec:memory [show\|forget]` | 查看或清除 AEC 对这个仓库的记忆。 |

- **`aec:skill-scout` 代理**（Haiku）阅读候选 skill，每个只返回一行。
- **项目记忆**在已安装 skill 不变时复用以前的选择。
- **行为评测**用真实的 `claude -p` 跑每个场景，分别在有 AEC 和没有 AEC 的情况下运行。

当任务涉及多个文件或领域时，核心 skill 也会自动加载。在终端里：`claude -p "/aec:select <your task>"`。

## 常见问题

**它不问就会做什么？** 阅读和分析、发现并排序 skill、制定计划、修改项目文件、
在本地运行测试、lint 和构建，并修复它自己引入的错误。

**什么时候会停下来问？** 部署或改动生产环境、破坏性迁移、删除数据、force-push
或改写历史、发送消息或付款、接触凭据之前，以及**安装** skill、插件、MCP 服务器
或全局包之前。

**AEC 会把我的代码发到别处吗？** AEC 自己不发起任何网络请求：它的脚本在本地运行，
只读取 skill 的 frontmatter 和项目文件。记忆保存在插件的数据目录里，并拒绝保存
看起来像凭据的值。Claude Code 本身照常工作。

## 文档

- [参考手册](../REFERENCE.md)（英文）：目录结构、token 预算、记忆、脚本、评测、已知限制。
- [场景](../../evals/SCENARIOS.md)：AEC 被测试的行为，以及哪些已经自动化。
- [工作流](../../skills/adaptive-engineering-core/references/workflow.md)和
  [安全边界](../../skills/adaptive-engineering-core/references/safety-boundaries.md)：skill 遵循的规则。
- [更新日志](../../CHANGELOG.md)：每个版本的变化。

## 参与贡献

提交 pull request 前请运行单元测试和 `claude plugin validate .`（CI 两者都会跑）。
修改 skill 文案时，请用 `--baseline` 运行受影响的评测用例，并附上前后对比表。
对用户可见的改动请记录在 `CHANGELOG.md`。

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="AEC 在 R3 评测中的每次运行成本：skill 从 $0.449 降到 $0.312，baseline 从 $0.392 降到 $0.277，低于 $0.350 的目标。" src="../cost-history-light.svg" />
  </picture>
</a>

<sub>R3 评测（`auth_reset_run`、`webhook_run`）每次运行的平均成本，每个用例重复 3 到 5 次。
前两轮的 baseline 仍会加载已安装的 AEC，最后一轮还去掉了用户的插件（封闭评测），
看这段下降时请记住这两点。在封闭评测这一轮，两个版本都是 6/6 通过。
数据：`docs/cost-history.json`；重新绘图：`python3 evals/cost_chart.py`。</sub>

## 许可证

MIT。见 [LICENSE](../../LICENSE)。

由 [reenji](https://github.com/reenji) 使用 [Claude Code](https://claude.com/claude-code) 打造。
