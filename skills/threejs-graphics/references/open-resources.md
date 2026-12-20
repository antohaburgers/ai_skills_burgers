# Открытые ресурсы для threejs-graphics

- [Three.js](https://github.com/mrdoob/three.js) (MIT): 3D-рендеринг, glTF и управление ресурсами. Версия каталога не команда обновить проект. Стабильность определяется сценой, тенями, DPR и размером текстур.
- [meshoptimizer / gltfpack](https://github.com/zeux/meshoptimizer) (MIT): Упрощение, переупорядочивание и компрессия геометрии. EXT_meshopt_compression требует декодер. Не упрощать коллизионную модель вместе с визуалом без проверки.
- [glTF Transform CLI](https://github.com/donmccurdy/glTF-Transform) (MIT): Офлайн-конвейер оптимизации glTF с контролем преобразований. Большое дерево зависимостей у CLI остаётся в сборочном окружении. Для некоторых преобразований нужны отдельные нативные инструменты.
- [Poly Haven (ассеты)](https://polyhaven.com/license) (CC0-1.0): Каталог CC0 PBR-материалов, HDRI и моделей. CC0 относится к ассетам, не сайту/логотипу. 4K HDRI и несколько карт дают лишнюю память; API не нужен для ручного отбора.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill threejs-graphics --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
