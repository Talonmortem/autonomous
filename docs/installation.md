# Развёртывание окружения Codex на Windows и Linux

В репозитории собраны 34 скилла, 15 пользовательских агентов, глобальные инструкции и конфигурация Codex. Можно использовать Codex CLI или Orca с подключённым Codex. Для обычной разработки достаточно native-режима Autonomous Team.

## 1. Установите зависимости

На обеих системах нужны:

- [Git](https://git-scm.com/downloads) для получения репозитория.
- [Python](https://www.python.org/downloads/) 3.11 или новее.
- [Node.js LTS](https://nodejs.org/en/download) с npm и npx для Codex и браузерных инструментов.
- [Codex CLI](https://github.com/openai/codex) с поддержкой пользовательских агентов. Установка через npm приведена ниже.
- [GitHub CLI](https://cli.github.com/) по необходимости для работы с GitHub Issues.
- [Blender](https://www.blender.org/download/) по необходимости для 3D-работы. Комплект Blender Skills 2.1.1 рассчитан на Blender 5.2 LTS и 5.3.

Для Orca установите саму Orca и её штатный скилл `orchestration` из дистрибутива Orca.

## 2. Windows (PowerShell)

Откройте PowerShell. Проверьте зависимости и при необходимости установите Codex CLI:

```powershell
git --version
py -3 --version
node --version
npm.cmd --version
npm.cmd install -g @openai/codex@latest
codex --version
```

Клонируйте репозиторий и создайте отдельное Python-окружение. Параметр Git предотвращает преобразование LF в CRLF в Bash-скриптах.

```powershell
git clone -c core.autocrlf=false https://github.com/Talonmortem/autonomous.git
cd autonomous
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe install.py --all --dry-run
.\.venv\Scripts\python.exe install.py --all
```

На время дальнейшей работы в том же терминале добавьте Python с PyYAML в PATH:

```powershell
$env:Path = "$(Resolve-Path .\.venv\Scripts);$env:Path"
python -c "import yaml; print(yaml.__version__)"
```

Файлы по умолчанию устанавливаются в `$env:USERPROFILE\.codex`. В командах скиллов вида `python3` на Windows используйте `python` из этого окружения. Для Git Bash используйте Windows Python, а для WSL следуйте инструкции Linux внутри WSL; эти среды имеют разные домашние каталоги и установки.

## 3. Linux (Bash)

Проверьте зависимости. Если ваша система использует пакетный менеджер, установите Git, Python 3.11+ с поддержкой `venv` и Node.js LTS через подходящий пакетный менеджер или официальные дистрибутивы.

```bash
git --version
python3 --version
node --version
npm --version
npm install -g @openai/codex@latest
codex --version
```

Устанавливайте npm-пакеты от своего пользователя. Для недоступного глобального каталога npm используйте пользовательскую установку Node.js.

```bash
git clone https://github.com/Talonmortem/autonomous.git
cd autonomous
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 install.py --all --dry-run
python3 install.py --all
python3 -c 'import yaml; print(yaml.__version__)'
```

Файлы устанавливаются в `~/.codex`. Для запуска из другого терминала активируйте это же виртуальное окружение или обеспечьте наличие PyYAML в используемом Python.

## 4. Что установится

```text
~/.codex/
├── AGENTS.md
├── config.toml
├── agents/            # 15 профилей Autonomous Team и OpenAI
└── skills/            # 34 скилла
```

Установщик использует стандартный домашний каталог пользователя. Если приложение настроено на нестандартный `CODEX_HOME`, проверьте его перед началом работы.

При совпадении файлов установщик пропускает их, при любом отличии останавливается до записи. Для уже настроенного Codex сначала сравните соответствующий файл из репозитория с действующим файлом, сохраните резервную копию обновляемых файлов и объедините нужные изменения. Например, из корня репозитория:

Windows:

```powershell
git diff --no-index "$env:USERPROFILE\.codex\config.toml" codex/config.toml
```

Linux:

```bash
git diff --no-index ~/.codex/config.toml codex/config.toml
```

Код возврата 1 у этой команды означает наличие различий. Существующие настройки провайдеров, ключей, доверия и разрешений нужно сохранить при объединении. После устранения конфликтов повторите пробную установку, затем обычную.

## 5. Провайдеры моделей

В `config.toml` уже сохранены параметры `codex-lb` и `deepseek`. Модели команды привязаны к `codex-lb`. Для работы той же команды на новом компьютере потребуется доступ к настроенному серверу и разрешение на используемые модели.

Переменные окружения:

| Провайдер | Переменная |
| --- | --- |
| codex-lb | `CODEX_LB_API_KEY` |
| DeepSeek | `DEEPSEEK_API_KEY` |

Введите нужный ключ в терминале, из которого будет запущен Codex. Для Windows PowerShell:

```powershell
$env:CODEX_LB_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'CODEX_LB_API_KEY' -AsSecureString)).Password
```

Для Linux Bash:

```bash
read -rsp 'CODEX_LB_API_KEY: ' CODEX_LB_API_KEY
printf '\n'
export CODEX_LB_API_KEY
```

Для DeepSeek используйте аналогичную команду с `DEEPSEEK_API_KEY`, если он нужен. Для GUI-приложения задайте переменные в пользовательской среде операционной системы или в поддерживаемом приложением хранилище секретов, чтобы они были доступны его процессу после перезапуска. Не записывайте значения ключей в Git.

Проверьте адреса `base_url` и `model_catalog_url` в установленном конфиге. Если сервер `codex-lb` находится на другом компьютере, используйте его доступный по сети адрес и штатный способ подключения. Сам сервер провайдера в этом репозитории отсутствует. Если вы используете иной провайдер, согласуйте `model_provider`, `model` и `model_reasoning_effort` в пользовательском конфиге и каждом нужном TOML в `agents/`.

Запустите `codex` и выполните короткий запрос для проверки доступности основной модели.

## 6. MCP и Playwright

В конфигурации уже описаны Playwright MCP, Chrome DevTools MCP и OriginKit. Node.js/npm должны быть видны процессу Codex. Проверьте регистрацию:

```text
codex mcp list
```

Проверьте клиент браузера, затем выполните простой запрос в новой сессии Codex к браузерному MCP. Для использования терминального скилла Playwright удобно установить отдельный CLI.

Windows (PowerShell):

```powershell
npm.cmd install -g @playwright/cli@latest
playwright-cli --help
```

Linux:

```bash
npm install -g @playwright/cli@latest
playwright-cli --help
```

Bash-обёртка Playwright на Windows запускается из Git Bash. Если MCP не может запустить `npx` на Windows, проверьте, доступен ли `npx.cmd` через `Get-Command npx.cmd`, и при необходимости укажите `cmd.exe` как команду с аргументами `/c`, `npx.cmd` и исходными аргументами сервера в локальном конфиге. Перезапустите Codex и повторите проверку.

OriginKit требует доступа к своему серверу. AI Asset Hub, MPFB и Kept Apartment устанавливаются и подключаются отдельно, поскольку их пути зависели от исходного Linux-компьютера. Для публикации GitHub Issues настройте доступ командой `gh auth login` и проверьте его через `gh auth status`.

## 7. Blender

Установите Blender. Скрипты используют Python, встроенный в Blender, и запускаются через внешний Python. Проверить установку можно из любой директории.

Windows (PowerShell):

```powershell
$runner = "$env:USERPROFILE\.codex\skills\blender-core\scripts\run_in_blender.py"
python $runner --list
python $runner --which
python $runner --tool env_report -- --limit 3
```

Если Blender не найден автоматически, задайте его фактический путь, например:

```powershell
$env:BLENDER_EXE = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
```

Linux:

```bash
runner="$HOME/.codex/skills/blender-core/scripts/run_in_blender.py"
python3 "$runner" --list
python3 "$runner" --which
python3 "$runner" --tool env_report -- --limit 3
```

При необходимости укажите фактический путь к исполняемому файлу через `export BLENDER_EXE=/path/to/blender`. Ожидайте каталог из 45 инструментов и JSON-отчёт с версией Blender и полем `ok: true`. Проверьте также, что процесс завершился с кодом 0. Для взаимодействия с открытой сценой понадобится отдельно настроенный Blender bridge или MCP.

## 8. Первый запуск Autonomous Team

Откройте нужный проект, запустите Codex и в его чате отправьте:

```text
$autonomous-team profile create в режиме native
```

Затем:

```text
$autonomous-team profile check
```

Это проверит профили команды и создаст проектную конфигурацию при первом вызове `create`. Если профиль уже существует, сверяйте его прежде, чем изменять. Убедитесь, что выбранные модели доступны вашему провайдеру. Для проверки планирования можно попросить подготовить цель без реализации:

```text
$autonomous-team goal prep md docs/plan.md
```

Используйте путь к существующему плану своего проекта. После согласования очереди можно запускать её штатными командами `run` и `resume` из [README](../README.md).

Для видимых дочерних чатов Orca используйте установленную Orca и её `orchestration`, а при создании нового профиля — режим `orca`. Скилл `orca-goal-manager` использует общий порядок Autonomous Team. Подготовка целей через `goal-prep-md` и `goal-prep-gh` создаёт очередь `.autonomous/<goal>/queue.yaml`, выполнение и возобновление идут через `$autonomous-team run <goal>` и `$autonomous-team resume <goal>`.

## 9. Проверка и обновление

На Windows проверьте установленный комплект из PowerShell:

```powershell
(Get-ChildItem "$env:USERPROFILE\.codex\agents" -Filter '*.toml' -File).Count
@(Get-ChildItem "$env:USERPROFILE\.codex\skills" -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }).Count
.\.venv\Scripts\python.exe -c "import tomllib; from pathlib import Path; tomllib.loads((Path.home()/'.codex/config.toml').read_text(encoding='utf-8')); print('Config OK')"
```

При чистой установке ожидаются 15 профилей и 34 скилла. Для проверки тестов комплекта на Linux из корня клона:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Для обновления сначала выполните `git pull --ff-only`, затем повторите соответствующую команду `install.py --all --dry-run`. При конфликте сравните изменения и обновите только нужные файлы после резервного копирования. Для уже установленных совпадающих файлов повторный запуск безопасен.

При переходе с прежней версии коллекции обновите целиком каталоги `goal-prep-md`, `goal-prep-gh` и `orca-goal-manager` после резервного копирования. Так устаревшие скрипты и форматы очереди не сохранятся рядом с актуальными инструкциями. Существующие планы и доказательства проекта сохраняйте и переносите в YAML-очередь с проверкой зависимостей и приёмки.

После обновления перезапустите Codex или Orca. Проверьте наличие скиллов, профилей, доступность моделей, MCP и используемых инструментов.

Установка и тесты комплекта проверены на Linux. Нативная работа на Windows, доступ к вашему серверу моделей и подключение внешних MCP требуют проверки на целевом компьютере.

Справка по [установке Codex CLI](https://github.com/openai/codex) и [конфигурации MCP](https://developers.openai.com/learn/docs-mcp).
