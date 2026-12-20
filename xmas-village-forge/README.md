# Christmas Village — Forge 1.21.11

Одна уникальная рождественская деревня на мир. Мод **один раз** находит снежный биом, вписывает в рельеф деревню 220×220 блоков
(срезает холмы, подсыпает ямы, делает плавный склон шириной 14 блоков) и переносит точку появления игроков на открытую местность
рядом с ней, но вне деревни. Только ванильные блоки и жители: ни новых блоков, ни предметов.

![Деревня](docs/images/overview_night.png)

В деревне: ёлка высотой 57 блоков, резиденция Санты, ледяной замок, ветряная мельница, часовня, таверна, 10 лавок на рынке,
теплица и поля, станция с поездом, река с мостами, каток, озеро с причалом и **три площадки салюта** (нажмите кнопку, и фейерверки запускаются сами).
Подробности: [docs/VILLAGE.md](docs/VILLAGE.md).

## Требования
* JDK 21
* Git
* Python 3.12 (только если хотите перегенерировать деревню, см. `tools/`)

## Быстрый старт
```bash
git clone <ваш-репозиторий>
cd xmas-village-forge
./gradlew build          # Windows: gradlew.bat build
```
Готовый мод: `build/libs/xmasvillage-1.0.0.jar`, его кладут в `mods/` клиента или сервера с Forge 1.21.11.

Для проверки в среде разработки: `./gradlew runClient`, создайте **новый мир с обычной генерацией** (не плоский).
Первая загрузка идёт заметно дольше обычной: мод ищет биом и вставляет деревню. В логе будут строки `[xmasvillage] ...`,
а координаты деревни и точки появления запишутся в `xmasvillage_placed.txt` в папке мира.

## Как это работает
`XmasVillageMod` подписывается на `ServerStartedEvent`. `Installer.install` выполняется при каждом запуске, но, если в папке мира
есть `xmasvillage_placed.txt`, ничего не делает. Иначе:

1. **Поиск места.** Ближайшие `snowy_plains` от точки (0, 0), вокруг них оценка площадок по сетке: доля снежного биома, перепад высот,
   вода. Для оценки используется `ChunkGenerator.getBaseHeight`, чанки при этом не генерируются.
2. **Подгонка рельефа.** По `surface.bin` для каждого столбца: внутри деревни земля приводится к уровню деревни
   (срез и подсыпка), снаружи на 14 блоков идёт склон: целевая высота плавно переходит от края деревни к природной.
   На склоне ставится заснеженная трава, деревья и прочее над новой поверхностью удаляются.
3. **Установка структуры** `xmasvillage:xmas_village` (`StructureTemplate.placeInWorld`) вместе с жителями.
4. **Точка появления.** От ворот на юг прокладывается тропинка, и `setworldspawn` ставится на открытом месте примерно в 38 блоках от края деревни.

## Структура репозитория
```
src/main/java/com/xmasvillage/     код мода (XmasVillageMod, Installer, SurfaceData)
src/main/resources/data/xmasvillage/
    structure/xmas_village.nbt     сама деревня (генерируется, лежит в репозитории)
    xmas/surface.bin               карта рельефа для подгонки (генерируется)
datapack/                          тот же файл структуры в виде датапака для осмотра без мода
tools/                             Python-конвейер, который создаёт и проверяет деревню (см. tools/README.md)
docs/                              описание и картинки
build.gradle, gradle.properties    сборка (шаблон официального Forge MDK для 1.21.11, ForgeGradle 7)
```

## Работа с деревней
Файлы в `src/main/resources/data` создаёт скрипт, чтобы мод собирался без Python. Изменили генератор — перегенерируйте и закоммитьте результат:
```bash
pip install -r tools/requirements.txt
python tools/build_all.py            # данные + проверка
python tools/build_all.py --images   # плюс картинки для docs/
```
Генерация детерминирована: два запуска дают побайтно одинаковые файлы. Проверка (`tools/pipeline/check.py`) падает при любой проблеме.
CI на GitHub делает то же самое и сверяет закоммиченные файлы с результатом генератора.

## Настройка
* `gradle.properties`: `forge_version` взят из официального шаблона (61.1.1). При необходимости поднимите до последней 61.x.
  Имя автора и описание тоже там.
* `Installer.RING` (14) должен совпадать с `RING` в `tools/pipeline/export_nbt.py`.
* Критерии выбора места и биомы: метод `Installer.findSite`.

## Что проверено и что нет
Проверено инструментами в `tools/`: все блоки и свойства существуют в 1.21.11; ничего не висит в воздухе; до всех дверей, кроватей и жителей можно дойти;
логика шести схем салюта верна; чтение `surface.bin` в Java совпадает с записью в Python; Java-код компилируется на заглушках классов
Minecraft/Forge; названия Forge-API (`ServerStartedEvent.BUS`, конструктор с `FMLJavaModLoadingContext`) сверены с официальным примером Forge.
Алгоритм подгонки рельефа прогнан в Python на искусственной холмистой местности ([картинки](docs/images)).

**Не проверено:** сборка настоящим Gradle, запуск в Minecraft, работа алгоритма на реальной генерации мира, поведение жителей и салюта в игре.
Если сборка выдаст ошибку, скорее всего это название метода Minecraft 1.21.11 в `Installer.java`; откройте issue с текстом ошибки.

## Загрузка в GitHub
```bash
git init
git add .
git commit -m "Christmas Village: first version"
git branch -M main
git remote add origin https://github.com/<вы>/xmas-village-forge.git
git push -u origin main
```

## English summary
A Forge 1.21.11 mod that places one unique, vanilla-only Christmas village per world in a snowy biome, blends the terrain around it
and moves the world spawn next to it (outside). The village data is generated by the Python pipeline in `tools/` and committed.
Build with `./gradlew build` (JDK 21). License: MIT.
