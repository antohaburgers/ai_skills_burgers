# Открытые ресурсы для npc-traffic-budget

- [Yuka](https://github.com/Mugen87/yuka) (MIT): Игровая модель поведения: steering, состояния, маршруты. Не полноценный симулятор транспорта; ближайшие соседи и навигация должны иметь лимит на кадр.
- [recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js) (MIT): Навигационная сетка и pathfinding. Для машин нужен граф полос, не navmesh. Размер основной npm-обвязки не включает генераторы/WASM; замер отдельно.
- [bitECS](https://github.com/NateTheGreatt/bitECS) (MPL-2.0): ECS для многократно обновляемых сущностей. Сначала профилирование; MPL-2.0 требует соблюдать условия для покрытых файлов при распространении, не путать с MIT.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill npc-traffic-budget --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
