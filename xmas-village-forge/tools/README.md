# tools — как создаётся деревня

```
generator/    генератор планировки и построек (Python, без зависимостей)
pipeline/
  conv.py          модель генератора -> настоящие состояния блоков Minecraft (лестницы, двери, кровати, ...)
  build_final.py   добавляет салютные установки, кровати, колокола, расставляет жителей, разрежает лес у края
  check.py         валидатор: реестр блоков 1.21.11, опоры, "висит в воздухе", достижимость, логика салютов. Падает при проблеме
  export_nbt.py    пишет структуру .nbt, surface.bin и датапак
  render.py        изометрический рендер для картинок
  simulate.py      прогон алгоритма подгонки рельефа на искусственной местности
build_all.py       запускает всё по порядку
fetch_registry.py  скачивает реестр блоков 1.21.11 (нужен проверке)
```

Запуск из корня репозитория:

```bash
pip install -r tools/requirements.txt
python tools/build_all.py            # данные
python tools/build_all.py --images   # плюс картинки в docs/images
```

* Результат пишется прямо в `src/main/resources/data/xmasvillage/` и `datapack/`.
* Промежуточные файлы лежат в `tools/out/` (не коммитятся).
* Генерация детерминирована (`PYTHONHASHSEED=0`, фиксированные сиды).

Где что менять: планировка, дома и ландшафт модели: `generator/world.py`, `plan.py`, `expand.py`;
жители, кровати, колокола, салюты: `pipeline/build_final.py`; формат структуры: `pipeline/export_nbt.py`.
