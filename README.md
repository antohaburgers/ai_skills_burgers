# AI Skills Burgers v0.1

Библиотека [Agent Skills](https://agentskills.io/specification) для [Codex](https://developers.openai.com/codex/skills/). Навык входит в контекст по мере использования. Профили подключают только нужные процессы, а `AGENTS.md` проекта остаётся у его владельца.

## Каталог открытых ресурсов

[Тематические индексы и Recommended](catalog/README.md): движки, физика, 3D, звуки, музыка и мобильная оптимизация.

## Подключить к проекту

Нужны Git для получения библиотеки и Python 3.9+ для установщика. На Windows используйте `py -3` вместо `python3`, если так запускается Python. Bash-обёртка доступна на Linux и macOS.

```sh
git clone https://github.com/antohaburgers/ai_skills_burgers.git
python3 ai_skills_burgers/scripts/install.py --list
python3 ai_skills_burgers/scripts/install.py --target /path/to/project --profile core --dry-run
python3 ai_skills_burgers/scripts/install.py --target /path/to/project --profile core
```

Укажите существующую папку проекта. Установщик копирует дерево выбранного навыка в `.agents/skills/<name>/`. Если нужны только отдельные навыки, используйте `--skills smart-debugging,quality-control`. Можно дополнить профиль через `--skills`. При ручной установке скопируйте папку навыка целиком. Для перехода на управление установщиком сначала переместите установленную вручную папку в резервное место и сравните содержимое после установки. Дополнение к проектным инструкциям опционально. [Шаблон AGENTS.md](templates/AGENTS.append.md)

| Профиль | Состав |
| --- | --- |
| core | efficient-coding, smart-debugging, quality-control |
| web | ui-ux-design, ios-optimization, github-deploy |
| game | efficient-coding, project-architecture, quality-control, ios-optimization |
| music | open-source-research, project-architecture, ios-optimization |

Профили game и music покрывают базовые процессы. [Предметные навыки и дополнительные профили](docs/project-skills.md) можно подключить отдельно. [Дорожная карта](docs/roadmap.md)

## Обновить, закрепить версию или удалить

Обновите локальный checkout библиотеки и повторите выбранную команду установки. Для воспроизводимости передайте существующий локальный тег или полный SHA через `--ref`. Установщик разрешает его в полный SHA и читает файлы из этого коммита. Без `--ref` он читает рабочее дерево. Для другого локального checkout используйте `--source /path/to/library`.

```sh
git -C ai_skills_burgers fetch origin
skills_commit=$(git -C ai_skills_burgers rev-parse origin/main)
python3 ai_skills_burgers/scripts/install.py --target /path/to/project --profile core --ref "$skills_commit"
python3 ai_skills_burgers/scripts/install.py --target /path/to/project --remove smart-debugging --dry-run
python3 ai_skills_burgers/scripts/install.py --target /path/to/project --remove smart-debugging
```

Чтобы повторить ту же установку позже, сохраните конкретное значение `skills_commit`. Manifest `.agents/skills/.ai-skills-burgers.json` хранит версию, SHA закреплённого коммита и SHA-256 файлов каждого управляемого навыка. Коммитьте его вместе с навыками. Смена профиля добавляет или обновляет выбранные навыки. Для удаления требуется `--remove`. Локальные правки, дополнительные файлы и занятые неуправляемые пути приводят к остановке. Перед повтором сохраните правки отдельно и восстановите исходное состояние управляемого каталога. Установщик проверяет пути, блокирует симлинки и распространённые признаки секретов, копирует только файлы навыков и не запускает их. Используйте доверенный исходник и проверяйте diff перед коммитом.

При прерванном установщике сначала проверьте, остался ли процесс, и сверяйте содержимое с manifest и Git. Если процесс остановлен, а рабочее дерево восстановлено, пустой каталог блокировки `.ai-skills-burgers.lock` можно удалить командой `rmdir`.

## Использовать навыки

Откройте свежую сессию Codex от корня проекта после установки. В поддерживающем явный вызов интерфейсе укажите имя навыка. Автовыбор зависит от клиента, версии и запроса.

- `$efficient-coding Добавь поиск по названию. Сохрани пагинацию и текущий контракт. Стратегия ECO.`
- `$smart-debugging Найди причину дубликатов при повторном импорте и проверь регрессию.`
- `$github-deploy Проверь сборку под /catalog/ и прямые ссылки. Публикацию не запускай.`
- `$ios-optimization Проверь, почему звук не возвращается после выхода из фона на iPhone.`

## Codex Cloud и телефон

1. Установите нужные навыки локально или задачей Codex в **целевом** репозитории. Закоммитьте `.agents/skills/` и отправьте ветку.
2. С телефона откройте Codex в поддерживаемом приложении или браузере, выберите этот репозиторий, окружение и ревизию с навыками. Начните новую задачу и укажите имя навыка и рабочий запрос. Проверьте обнаружение навыка в интерфейсе, если он показывает этот список, или по доступной трассе выполнения.
3. Для временного подключения можно выполнить установку из setup script. Проверьте доступ окружения к исходному GitHub-репозиторию, точную ревизию, наличие Git/Python, каталог проекта и обнаружение навыков при старте агента. Для кешированных окружений проверьте также maintenance script. При проблемах с обнаружением используйте коммит в целевом репозитории и новую задачу.

Пример setup script при рабочем каталоге в корне целевого репозитория и доступном источнике. Подставьте полный SHA из доверенного checkout.

```sh
set -eu
project_dir="$PWD"
library_dir=$(mktemp -d)
trap 'rm -rf -- "$library_dir"' EXIT
skills_commit=REPLACE_WITH_FULL_COMMIT_SHA
git clone https://github.com/antohaburgers/ai_skills_burgers.git "$library_dir"
git -C "$library_dir" checkout --detach "$skills_commit"
python3 "$library_dir/scripts/install.py" --target "$project_dir" --profile core --ref "$skills_commit"
```

Cloud проверяет доступность репозитория и окружения для каждой задачи. Ссылка на эту библиотеку сама по себе навыки не подключает. Тесты структуры не измеряют качество активации и расход токенов. [Agent Skills в Codex](https://developers.openai.com/codex/skills/) · [Окружения Codex Cloud](https://developers.openai.com/codex/cloud/environments/)

## Проверка и происхождение

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

Версия хранится в `VERSION`. Сторонний код и ассеты не включены, общая лицензия проекту не назначена. Установщик и тесты используют стандартную библиотеку Python, Git нужен для закреплённых ревизий. Навыки не требуют дополнительных платных сервисов или фоновых агентов. Доступ к Codex определяется условиями самого сервиса.

Изменения версий, сценарии и методика проверки доступны в репозитории. [CHANGELOG](CHANGELOG.md) · [Протокол оценки](docs/evaluation.md) · [Примеры OpenAI](https://developers.openai.com/blog/skills-agents-sdk) · [Методика оценки OpenAI](https://developers.openai.com/blog/eval-skills)
