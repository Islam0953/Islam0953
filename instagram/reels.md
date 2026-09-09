# Рилсы

## Пилот 01 — «Что на самом деле выдаёт дорогой интерьер»

~30 сек, 8 кадров. Лицо нужно в двух, предплечья не видны нигде.

**Почему это должно зайти:** не «смотрите как красиво», а «вот как устроено, и это не то, что вы думаете». Работает на моём реальном доступе к high-end, а не на репостах. Плюс макро-фактуры — самое сильное, что умеет ИИ: нет лиц, нет кистей, нет сложной физики.

### Раскадровка

| # | Сек | Кадр | Закадр |
|---|---|---|---|
| 1 | 0–3 | Макро: теневой зазор у пола, плинтуса нет, скользящий свет | «Дорогой интерьер выдаёт не мрамор. А вот эта щель в пять миллиметров.» |
| 2 | 3–7 | Отъезд: стена целиком, чистая линия по периметру | «Это теневой шов. Плинтуса нет — стена просто заканчивается.» |
| 3 | 7–11 | Я со спины, иду через комнату, руки в карманах | «Стоит втрое дороже плинтуса. Потому что штукатур обязан выйти в ноль.» |
| 4 | 11–15 | Макро: дверь от пола до потолка, скрытая коробка | «Второе — двери. Дорогая дверь всегда до потолка. Всегда.» |
| 5 | 15–19 | Макро: стык камня на углу, прожилка продолжается | «Третье — камень. Прожилка не обрывается на углу. Она продолжается.» |
| 6 | 19–24 | Раскладка сверху: камень, шпон, латунь, шёлк, чертёж | «Book-match. Плиту режут из одного блока и раскрывают как книгу. Половина блока — в отход.» |
| 7 | 24–28 | Я у окна, три четверти со спины, Лондон, вечерний свет | «Дорого — это не то, что видно.» |
| 8 | 28–30 | Статика: комната целиком, тишина | «Это то, чего не видно.» |

Подписки не просим — именно это убивает такие ролики. В первый комментарий: «Какую деталь разобрать следующей?»

### Промпты

Кадры с человеком — обязательно + блок из `character.md` и негативный промпт оттуда же.

**1**
```
Extreme macro, shallow depth of field. A precise 5mm shadow gap where
a plaster wall meets a pale oak floor — no skirting board. Raking
late-afternoon light grazes along the gap. Camera slowly dollies left,
gap stays razor sharp. Mid-century interior, warm neutral plaster,
film grain, anamorphic, 35mm. No people.
```

**2**
```
Slow dolly back from a macro shadow gap to reveal a full plaster wall
in a mid-century London apartment. One clean unbroken line runs the
whole perimeter where wall meets pale oak floor. Tall windows, soft
overcast daylight. Anamorphic, shallow depth of field, film grain.
No people.
```

**3** — [CHARACTER BLOCK] +
```
Seen from behind, walking slowly away from camera through a large
mid-century London apartment, hands in trouser pockets, blazer moving
with the step. Tall windows, evening light. Camera tracks behind him
at waist height. Shallow depth of field, face never visible.
```

**4**
```
Macro tracking shot along the edge of a full-height flush door,
floor to ceiling, concealed frame, no architrave, matte lacquer in
deep olive. A slim brushed-bronze lever handle. Raking light reveals
a perfect 4mm reveal line. Anamorphic, film grain. No people.
```

**5**
```
Extreme macro slowly craning across an internal corner where two
book-matched marble slabs meet. The vein runs continuously across the
corner without breaking. Deep green marble with white veining, honed
finish. Museum lighting, soft falloff. Anamorphic. No people, no hands.
```

**6**
```
Top-down flat lay on a dark walnut table: a book-matched marble
sample, smoked oak veneer, brushed brass strip, heavy raw silk swatch,
a rolled architectural drawing. Museum-quality expensive materials.
Soft directional window light, deep shadows. Camera pushes in slowly.
No hands, no people.
```

**7** — [CHARACTER BLOCK] +
```
Standing at a tall window, three-quarter view from behind, looking out
over a London rooftop skyline at golden hour. Warm rim light on the
shoulder of the blazer. Camera drifts slowly right. Face not visible.
Shallow depth of field, anamorphic, film grain.
```

**8**
```
Static wide shot of a mid-century London living room at dusk. Warm
plaster walls, book-matched marble fireplace, low walnut furniture,
one sculptural floor lamp lit. No camera movement. Anamorphic,
film grain. No people.
```

### Продолжение серии

Теневые швы → двери → камень → свет → фурнитура → штукатурка → плинтус → потолки. Двадцать выпусков без выдумывания.

## Разборы своих рилсов

| Рилс | Досмотры | Охват | Что сработало | Что нет |
|---|---|---|---|---|
|  |  |  |  |  |
