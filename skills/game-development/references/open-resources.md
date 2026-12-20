# Открытые ресурсы для game-development

- [Kontra.js](https://github.com/straker/kontra) (MIT): Минимальный Canvas 2D игровой каркас. Сперва сравнить с собственным коротким loop; WebGL, физику и сеть не предоставляет.
- [Phaser](https://github.com/phaserjs/phaser) (MIT): Сцены, спрайты, ввод и игровой каркас. Сверить версию примеров с версией зависимости; не замена рабочего Canvas только ради API.
- [PixiJS](https://github.com/pixijs/pixijs) (MIT): 2D-рендеринг и атласы без полноценного игрового движка. Начать с WebGL; боевая логика и сохранения отдельно. Не переносить игру до сравнения размеров и кадров.
- [Colyseus](https://github.com/colyseus/colyseus) (MIT): Мультиплеер с комнатами и синхронизируемым состоянием. GitHub Pages хостит лишь клиент; для сетевой игры нужен сервер. Не отправлять управление или весь мир каждую отрисовку.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill game-development --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
