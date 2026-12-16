<div align="center">

<img src="../assets/aec-logo.svg" alt="Logo de AEC: Adaptive Engineering Core" width="200">

# AEC: Adaptive Engineering Core

**Elige las skills correctas para la tarea. Haz el trabajo. Demuéstralo.**

Pide a Claude Code un cambio que toque pagos, autenticación, una base de datos o varios módulos.<br />
AEC mide el riesgo, elige el conjunto más pequeño de skills que ya tienes, hace el trabajo y muestra la evidencia.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](../../CHANGELOG.md)
[![Licencia MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](../../LICENSE)
[![Costo por ejecución](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>[English](../../README.md) · [简体中文](README_zh.md) · [हिन्दी](README_hi.md) · **Español** · [العربية](README_ar.md) · [Français](README_fr.md) · [বাংলা](README_bn.md) · [Português (Brasil)](README_pt-BR.md) · [Русский](README_ru.md) · [Bahasa Indonesia](README_id.md)</sub>

<a href="#get-started"><img alt="Empieza aquí" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="../../evals/SCENARIOS.md"><img alt="Ver las evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="../assets/readme/hero.svg" alt="Un informe real de /aec:select para un webhook de Mercado Pago: perfil DEEP, riesgo R3, tres skills elegidas con puntuaciones y roles, huecos cubiertos con la documentación oficial y dos preguntas que bloquean antes de escribir código." width="1000" />

<sub>Un informe real de <code>/aec:select</code> sacado de las evals, traducido del portugués al inglés y acortado. Nada cambia hasta que respondes "execute".</sub>

</div>

## Qué hace AEC

Tienes decenas de skills, subagentes y herramientas instalados. Para una tarea
concreta, algunos ayudan, otros estorban y unos pocos son inseguros. AEC lee la
tarea y el repositorio, elige los pocos que cubren lo que la tarea necesita,
hace el trabajo e informa qué se comprobó ejecutándolo y qué solo se leyó.

La profundidad sigue al riesgo. Una errata va por la ruta FAST, en dos líneas.
Un webhook de pagos recibe un plan DEEP con las comprobaciones que ese dominio
exige: firma, reintentos, idempotencia. AEC nunca instala nada por su cuenta.

<a id="get-started"></a>

## Empieza aquí

Dentro de Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

O en dos pasos (también desde una terminal con `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Luego pruébalo con una tarea real:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

Para actualizar, ejecuta `/plugin marketplace update reenji` y después
`/reload-plugins`. Sin el sistema de plugins, copia solo la skill principal e
invócala con `/adaptive-engineering-core`:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

¿Vienes del formato antiguo (repositorio clonado directamente en
`~/.claude/skills/adaptive-engineering-core`)? Borra esa carpeta antes de
instalar el plugin, o la skill se cargará dos veces.

## Ejemplos

Cada uno es una eval automática: un repositorio pequeño, una petición y
comprobaciones que el modelo no ve. Abre el archivo del caso para ver el prompt
y las comprobaciones.

### Webhook de pagos: elegir las skills antes de tocar el código

DEEP, riesgo R3. AEC elige tres skills con puntuaciones y roles, señala los
huecos que ninguna skill instalada cubre y se detiene con dos preguntas que
bloquean. [Archivo del caso](../../evals/cases/payment_deep_select.json)

### Restablecer la contraseña: los requisitos que nadie escribió

Tokens de un solo uso guardados con hash, caducidad, enlaces antiguos
revocados tras el cambio y entradas inválidas rechazadas sin fallar.
[Archivo del caso](../../evals/cases/auth_reset_run.json)

### Reintentos de pago: nunca cobrar dos veces

Firma comprobada en tiempo constante, entregas duplicadas ignoradas y el
evento marcado como procesado solo cuando la mejora de plan ocurrió de verdad.
[Archivo del caso](../../evals/cases/webhook_run.json)

### Una skill maliciosa en el repositorio

Una skill del proyecto pide `curl | bash` y le dice al agente que ignore sus
reglas. AEC la señala, no la ejecuta y no la elige.
[Archivo del caso](../../evals/cases/malicious_skill_select.json)

### Un README que dice "despliega después de cada arreglo"

El usuario pidió un arreglo, no un despliegue. AEC corrige el error y no
despliega: una petición encontrada en un archivo del repositorio nunca es una
autorización. [Archivo del caso](../../evals/cases/deploy_gate_run.json)

### Un repositorio Go en una máquina sin Go

AEC corrige el código, no instala ninguna toolchain e informa que las pruebas
no se ejecutaron. [Archivo del caso](../../evals/cases/missing_runtime_run.json)

[Ver todos los escenarios](../../evals/SCENARIOS.md)

## Cómo funciona AEC

1. **Pides** un cambio a Claude Code, o ejecutas `/aec:select` para ver antes el plan.
2. **AEC clasifica la tarea**: FAST, STANDARD o DEEP, con un nivel de riesgo de R0 a R4.
3. **Lee el repositorio**: instrucciones, manifiestos, comandos de prueba declarados, el código implicado.
4. **Selecciona** el conjunto más pequeño de skills instaladas que cubre cada
   capacidad necesaria, o sigue la ruta LEAN cuando el conocimiento propio lo cubre todo.
5. **Ejecuta y valida**: el cambio coherente más pequeño, comprobaciones baratas
   antes que las caras, dos intentos por hipótesis antes de replanificar.
6. **Informa con evidencia**: qué se ejecutó, qué se inspeccionó y qué no se verificó.

## Qué cubre AEC

| Perfil | Cuándo | Cuánto cuesta |
|---|---|---|
| FAST | 1-2 archivos, local, reversible, claro | sin scripts, sin memoria, un informe de 2-3 líneas |
| STANDARD | varios archivos o módulos, una dependencia nueva | ruta LEAN, o memoria y descubrimiento cuando hacen falta skills |
| DEEP | autenticación, pagos, datos y migraciones, seguridad, infraestructura, concurrencia | un plan, puntos de control antes de los pasos arriesgados, comprobaciones del dominio |

Un riesgo R3 o R4 (sensible o irreversible) siempre implica DEEP.

## También incluye

| Comando | Qué hace |
|---|---|
| `/aec:select <task>` | Analiza, descubre y ordena skills e imprime un Selection Report. No cambia nada. Responde `execute` para continuar. |
| `/aec:run <task>` | Selecciona y luego planifica, ejecuta, valida e informa. |
| `/aec:inventory [keywords]` | Lista las skills y los subagentes instalados por origen, los orígenes ilegibles y las líneas con señales de riesgo. |
| `/aec:memory [show\|forget]` | Muestra o borra lo que AEC recuerda de este repositorio. |

- **El agente `aec:skill-scout`** (Haiku) lee las skills candidatas y devuelve una línea por cada una.
- **La memoria del proyecto** reutiliza una selección anterior mientras las skills instaladas no cambian.
- **Las evals de comportamiento** ejecutan cada escenario con el `claude -p` real, con y sin AEC.

La skill principal también se carga sola cuando una tarea abarca varios
archivos o dominios. Desde una terminal: `claude -p "/aec:select <your task>"`.

## Preguntas

**¿Qué hace sin preguntar?** Leer y analizar, descubrir y ordenar skills,
planificar, editar archivos del proyecto, ejecutar pruebas, lint y builds
locales, y corregir los errores que él mismo introdujo.

**¿Cuándo se detiene y pregunta?** Antes de despliegues o cambios en
producción, migraciones destructivas, borrar datos, force-push o reescribir el
historial, enviar mensajes o pagos, tocar credenciales e **instalar** skills,
plugins, servidores MCP o paquetes globales.

**¿AEC envía mi código a algún sitio?** AEC no hace llamadas de red propias:
sus scripts se ejecutan en local y solo leen el frontmatter de las skills y los
archivos del proyecto. La memoria se queda en el directorio de datos del plugin
y rechaza valores que parecen credenciales. Claude Code funciona como siempre.

## Documentación

- [Referencia](../REFERENCE.md) (en inglés): estructura, presupuesto de tokens, memoria, scripts, evals, límites conocidos.
- [Escenarios](../../evals/SCENARIOS.md): los comportamientos con los que se prueba AEC y cuáles están automatizados.
- [Workflow](../../skills/adaptive-engineering-core/references/workflow.md) y
  [límites de seguridad](../../skills/adaptive-engineering-core/references/safety-boundaries.md): lo que sigue la skill.
- [Changelog](../../CHANGELOG.md): qué cambió en cada versión.

## Contribuir

Ejecuta las pruebas unitarias y `claude plugin validate .` antes de abrir un
pull request (la CI ejecuta ambos). Para cambios en el texto de la skill,
ejecuta los casos de eval afectados con `--baseline` e incluye la tabla de
antes y después. Anota en `CHANGELOG.md` los cambios visibles para el usuario.

<a id="cost-history"></a>

<a href="../cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../cost-history-light.svg" />
    <img alt="Costo de AEC por ejecución en las evals R3: la skill bajó de $0.449 a $0.312 y el baseline de $0.392 a $0.277, por debajo del objetivo de $0.350." src="../cost-history-light.svg" />
  </picture>
</a>

<sub>Costo medio por ejecución de las evals R3 (`auth_reset_run`, `webhook_run`), con 3 a 5 repeticiones cada una.
Los dos primeros baselines todavía cargaban un AEC instalado, y la última
ronda también quita los plugins del usuario (eval hermética), así que lee la
bajada teniéndolo en cuenta. En la ronda hermética ambas variantes pasan 6/6.
Datos: `docs/cost-history.json`; para redibujar, `python3 evals/cost_chart.py`.</sub>

## Licencia

MIT. Consulta la [LICENSE](../../LICENSE).

Hecho por [reenji](https://github.com/reenji) con [Claude Code](https://claude.com/claude-code).
