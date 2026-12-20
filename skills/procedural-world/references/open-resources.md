# Открытые ресурсы для procedural-world

- [simplex-noise](https://github.com/jwagner/simplex-noise.js) (MIT): Детерминированное поле высот и плотности. На границах проверять равноценные выборки; дороги, реки и правила застройки придумывать отдельными алгоритмами. Alea — необязательный отдельный PRNG.
- [Earcut](https://github.com/mapbox/earcut) (ISC): Триангуляция плоских контуров с отверстиями. Не исправляет все самопересечения; проверять геометрию OSM, проецировать координаты. Не генератор зданий.
- [Kenney City Kit (Roads)](https://kenney-assets.itch.io/city-kit-roads) (CC0-1.0): Модульные низкополигональные секции дорог. ZIP не на страницу: экспортировать только используемые модули, сверить масштаб и коллизии. Не генератор.
- [Quaternius Ultimate Nature Pack](https://quaternius.com/packs/ultimatenature.html) (CC0-1.0): Low-poly растительность и камни. ZIP не загружать целиком. Следить за пересекающимися прозрачными кронами и тенями.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill procedural-world --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
