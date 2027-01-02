# OpenCodeSkills

[![License](https://img.shields.io/github/license/krotname/OpenCodeSkills?style=flat-square)](LICENSE)
[![OpenCode](https://img.shields.io/badge/OpenCode-skills-18181b?style=flat-square)](https://opencode.ai/docs/skills/)
[![MCP](https://img.shields.io/badge/MCP-stdio-2563eb?style=flat-square)](mcp/opencode-subagents/README.md)
[![Node.js](https://img.shields.io/badge/Node.js-22%2B-16a34a?style=flat-square&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Git worktrees](https://img.shields.io/badge/Git-isolated_worktrees-f59e0b?style=flat-square&logo=git&logoColor=white)](https://git-scm.com/docs/git-worktree)

Запускайте независимые задачи OpenCode в отдельных Git worktree и проверяйте результаты перед объединением изменений. В набор входят шесть штатных навыков и stdio MCP-сервер: он ограничивает параллельную работу и возвращает статус, код завершения, stdout и stderr каждой задачи.

**Быстрый переход:** [Установка](#быстрый-старт) · [Навыки](#навыки) · [Настройка MCP](mcp/opencode-subagents/README.md) · [Пример двух задач](examples/parallel-demo.mjs) · [English](README.en.md)

## Зачем это нужно

- **Разделить изменения:** каждая Git-задача получает свою ветку и worktree.
- **Ограничить параллельную работу:** до четырёх активных запусков, тайм-ауты и отмена.
- **Проверить результат:** код завершения, настоящий файл и diff перед объединением.
- **Сохранить команды:** аргументы PowerShell и Unicode при работе через SSH и WinRM.

## Навыки

| Компонент | Польза |
| --- | --- |
| [Параллельные агенты](opencode-parallel-agents/SKILL.md) | Разделение задач, сбор результатов и объединение проверенных изменений |
| [Вызовы PowerShell](powershell-invocation/SKILL.md) | Аргументы и Unicode при работе через PowerShell, SSH и WinRM |
| [Разбор GitHub CI](gh-fix-ci/SKILL.md) | Поиск причины упавшей проверки GitHub Actions |
| [Проверка реестра](registry-manager/SKILL.md) | Проверить, что изменилось только нужное поле записи CSV |
| [Архив сканов](archive-source-documents/SKILL.md) | Найти пропущенные листы, повторы и лишние файлы до OCR |
| [Документ в PDF](use-libreoffice/SKILL.md) | Создать PDF в отдельном профиле LibreOffice и проверить число страниц |
| [MCP-сервер OpenCode](mcp/opencode-subagents/README.md) | `spawn`, `wait`, `result`, `cancel`; отдельные Git-ветки |
| [Auto-approve safety prompts](auto-approve-safety-prompts/README.md) | Автоматическое подтверждение ограниченного списка безопасных команд OpenCode |

## Быстрый старт

**Попробовать без OpenCode.** Скачайте репозиторий и выполните в его корне `python scripts/test_portable.py` (Python 3.10+). В тестах есть реестр на 50 000 строк, пропущенный оборот листа и PDF от прошлого запуска. Для ручной проверки конвертации нужны LibreOffice и qpdf. Примеры команд есть в каждом из трёх навыков.

**Для параллельных задач**

Нужны **Node.js 22+**, **Git**, **OpenCode CLI** и авторизованный провайдер, который поддерживает модель сервера. Для разбора CI также нужны **Python 3.10+** и авторизованный **GitHub CLI (`gh`)**.

Выполните команды из проекта, в который устанавливаете навыки:

```sh
git clone https://github.com/krotname/OpenCodeSkills.git
mkdir -p .opencode/skills
cp -R OpenCodeSkills/opencode-parallel-agents OpenCodeSkills/powershell-invocation OpenCodeSkills/gh-fix-ci OpenCodeSkills/registry-manager OpenCodeSkills/archive-source-documents OpenCodeSkills/use-libreoffice .opencode/skills/
node OpenCodeSkills/scripts/verify.mjs
```

<details>
<summary>PowerShell</summary>

```powershell
git clone https://github.com/krotname/OpenCodeSkills.git
New-Item -ItemType Directory -Path .opencode/skills -Force | Out-Null
Copy-Item -Recurse -Path OpenCodeSkills/opencode-parallel-agents, OpenCodeSkills/powershell-invocation, OpenCodeSkills/gh-fix-ci, OpenCodeSkills/registry-manager, OpenCodeSkills/archive-source-documents, OpenCodeSkills/use-libreoffice -Destination .opencode/skills
node OpenCodeSkills/scripts/verify.mjs
```

</details>

Проверка использует управляемый тестовый CLI и не обращается к модели. Копируйте папки навыков целиком, включая helper и лицензию `gh-fix-ci`. Для глобальной установки используйте каталог `~/.config/opencode/skills`.

Навыку параллельной работы также нужна [настройка MCP-сервера](mcp/opencode-subagents/README.md#configure). Остальные навыки работают независимо. Этот же stdio-сервер можно подключить к совместимым MCP-клиентам.

## Как работают параллельные задачи

```mermaid
flowchart LR
    C[Координатор] --> M[MCP-сервер OpenCode]
    M --> A[Задача A: ветка и worktree A]
    M --> B[Задача B: ветка и worktree B]
    A --> RA[Код завершения + файл + diff A]
    B --> RB[Код завершения + файл + diff B]
    RA --> V[Проверка и объединение]
    RB --> V
```

Сначала вызовите `spawn` для обеих задач, затем ждите результаты. `wait` отслеживает запуск, `result` возвращает статус и вывод, `cancel` останавливает точный запуск. [Параметры и результаты инструментов](mcp/opencode-subagents/README.md#configure).

## Попробовать пример двух задач

```sh
cd OpenCodeSkills
node examples/parallel-demo.mjs
```

Демо делает **два настоящих обращения к модели** в разных worktree, выводит идентификаторы запусков и каталоги, затем проверяет файлы:

| Файл | Проверяемое содержимое |
| --- | --- |
| `parallel-demo.txt` | `PARALLEL_TEXT_OK` |
| `parallel-demo.json` | `{"ok":true,"task":"parallel-json"}` |

Перед запуском прочитайте [настройку MCP](mcp/opencode-subagents/README.md). Сервер выбирает бесплатную модель и переключает её при отказе или лимите. GPT‑6.1 Sol допускается только по локальному разрешению с датой истечения; запрос не меняет эту политику. Исчерпание цепочки отмечается как неуспешный запуск.

## Объединение изменений

- Worktree создаётся от **закоммиченного HEAD**; незакоммиченные изменения не копируются.
- Ветки **не сливаются автоматически**. Сначала проверьте diff и файлы с результатом.
- В негитовом каталоге действует **блокировка на одного писателя**.
- Сохраняйте выданный worktree, пока нужны созданные в нём файлы.

## Обновления и участие

Нашли воспроизводимую ошибку? [Откройте issue](https://github.com/krotname/OpenCodeSkills/issues) с командой, ожидаемым и фактическим результатом. Небольшие pull request с отдельным исправлением тоже приветствуются.

Это выбранное публичное ядро приватного источника. Экспорт допускает только перечисленные файлы и проверяет их до публикации; приватная история не переносится. Независимая правка публичного файла останавливает следующий экспорт до согласования с источником.

## Лицензия и автор

[Apache-2.0](LICENSE). Исходные лицензии и атрибуция сторонних компонентов сохранены в [NOTICE](NOTICE) и [gh-fix-ci/LICENSE.txt](gh-fix-ci/LICENSE.txt).

Автор: [Андрей Овчаренко (@krotname)](https://github.com/krotname).
