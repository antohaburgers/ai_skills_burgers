# Открытые ресурсы для vehicle-physics

- [cannon-es](https://github.com/pmndrs/cannon-es) (MIT): 3D-физика JS и RaycastVehicle. Давность релиза и сложные стопки требуют проверки; RaycastVehicle не готовая трансмиссия или реалистичная грязь.
- [Rapier JS (compat)](https://rapier.rs/docs/user_guides/javascript/getting_started_js/) (Apache-2.0): 3D-столкновения, формы и шаг мира, JS/WASM. Асинхронная инициализация. compat включает WASM в JS и увеличивает объём; сравнить с обычным пакетом и измерить cold start. Исходники переехали в dimforge/rapier/typescript.
- [Kenney Car Kit](https://kenney.nl/assets/car-kit) (CC0-1.0): Low-poly машины и транспорт. Проверить pivot колёс и масштаб; комплект не задаёт двигатель или жёсткость кузова.
- [Freesound](https://freesound.org/help/faq/) (Per asset: CC0 / CC BY / CC BY-NC и старые варианты): Каталог полевых записей, окружения, шагов и моторов. Лицензия на каждом файле; CC BY требует атрибуцию, NC исключать из коммерческого набора. Не считать тег лицензии гарантией прав на чужие записи.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill vehicle-physics --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
