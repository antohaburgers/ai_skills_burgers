# Предметные навыки

Навыки доступны выборочно. Существующие core, web, game и music не изменены. Дополнительные профили:

| Профиль | Для чего | Навыки |
| --- | --- | --- |
| browser-game | Браузерная 3D-игра и мир | game-development, threejs-graphics, procedural-world, quality-control |
| vehicle-game | Автофизика и дороги | vehicle-physics, procedural-world, threejs-graphics, quality-control |
| roblox-game | Перенос и проверка в Roblox | roblox-project-port, vehicle-physics, quality-control |
| music-studio | Композиция, аудио и локальная модель | music-composition, audio-engine, local-ai-models, ios-optimization |
| offline-catalog | Мобильный каталог и офлайн | interactive-catalog, pwa-development, ios-optimization, github-deploy |
| editorial-web | Повторяющийся веб-выпуск | editorial-publishing, quality-control, github-deploy |

Для точного изменения выбирай один навык:
```sh
python3 scripts/install.py --target /path/to/project --skills pwa-development --dry-run
python3 scripts/install.py --target /path/to/project --profile vehicle-game --dry-run
```
Для NPC/трафика добавь `--skills npc-traffic-budget` к игровому профилю только если нужен. Остальные предметные навыки загружаются клиентом по задаче, а не все сразу. Dry run не устанавливает навыки; перед фактической установкой проверь выбранный список и убери этот флаг.

Сценарии в `tests/skill-scenarios.tsv` задают ожидаемую маршрутизацию, а не доказывают автоматическую активацию Codex. Самостоятельная проверка устройства, среды и проекта остаётся отдельной задачей.
