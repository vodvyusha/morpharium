# Данные для работы без сервера

Это фиксированные примеры из [OpenAPI](../openapi.yaml). Работают [health](health.response-200.json), GET /api/v1/catalog с [версионируемым JSON](../../data/morph-catalog.seed.json) и [фото для сравнения](../../docs/photos.md). Расчёт пока доступен только в примерах.

| Ситуация | Запрос | Ответ |
| --- | --- | --- |
| Два носителя Hypo | [JSON](hypoCarriers.request.json) | [200](hypoCarriers.response-200.json) с раздельными фенотипами и носительством |
| Два Leatherback, явно выбрана модель неполного доминирования | [JSON](classicLeatherbacks.request.json) | [200](classicLeatherbacks.response-200.json) с вероятностью Silkback и ссылкой через `source_id` |
| Другая версия каталога | Изменить только `catalog_version` | [409](catalogMismatch.response-409.json) |
| Неизвестный Hypo | Вместо пары у A поставить `null` для проверки отказа | [422](unknownGenotype.response-422.json) |
| Отложенный локус | Добавить `zero` в генотип A для проверки отказа | [422](unsupportedMorph.response-422.json) |
| Данные временно недоступны | Каталог или расчёт | [503](unavailable.response-503.json) |

Поле `probability` хранит точную дробь. Для подписи умножьте числитель на 100 и разделите на знаменатель. В блоке `loci.hypo` видны 50% носителей среди всех потомков, в `phenotypes` те же носители включены в 75% без проявленного Hypo. Подробности и ошибки — в [архитектуре](../../docs/architecture.md).
