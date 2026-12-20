# Открытые ресурсы для audio-engine

- [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) (CC0-1.0): Готовые короткие звуки кнопок и событий. Не загружать весь пакет; стерео не нужно для большинства UI-звуков.
- [Freesound](https://freesound.org/help/faq/) (Per asset: CC0 / CC BY / CC BY-NC и старые варианты): Каталог полевых записей, окружения, шагов и моторов. Лицензия на каждом файле; CC BY требует атрибуцию, NC исключать из коммерческого набора. Не считать тег лицензии гарантией прав на чужие записи.
- [jsfxr](https://github.com/chr15m/jsfxr) (Unlicense): Генератор коротких синтетических эффектов. Не заменяет полевые записи двигателя; код по Unlicense, чужие готовые пресеты/файлы проверять отдельно.
- [SpessaSynth](https://github.com/spessasus/SpessaSynth) (Apache-2.0): Воспроизведение MIDI через SoundFont. Лицензия синтезатора не распространяется на SF2/SF3. Холодная загрузка, декодирование и память банка измеряются отдельно.
- [GeneralUser GS](https://github.com/mrbumpy409/GeneralUser-GS/blob/main/documentation/LICENSE.txt) (GeneralUser GS License v2.0): GM/GS SoundFont для прототипа MIDI. Собственная лицензия допускает коммерческое создание музыки, но автор прямо предупреждает о неполном происхождении семплов. Распространение банка в платном продукте требует отдельной проверки, не Recommended.

Полный каталог не нужен для выполнения навыка. Если этих вариантов недостаточно, в [репозитории Burgers](https://github.com/antohaburgers/ai_skills_burgers) найди каталог или [рабочий PR](https://github.com/antohaburgers/ai_skills_burgers/pull/4) до слияния и вызови `python3 scripts/catalog.py --skill audio-engine --recommended` из checkout библиотеки. Это первичный отбор; проверяй закреплённые версии, лицензии активов и реальную производительность.
