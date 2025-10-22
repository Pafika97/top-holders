# Top Holders — крупнейшие держатели токенов

Утилита командной строки для вывода топ‑кошельков держателей токенов выбранных проектов.
Поддерживает EVM‑сети через **Covalent** (по умолчанию) или **Moralis**, а также **Solana** через **Solscan** (без ключа).

> ⚠️ Замечание: список бирж/контрактов может присутствовать среди крупных кошельков. 
> Добавьте флаг `--exclude-contracts` для примитивной фильтрации по меткам (если провайдер их отдаёт).

## Установка

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # и впишите ваш COVALENT_API_KEY или MORALIS_API_KEY
```

Получить ключ:
- Covalent: https://www.covalenthq.com/platform/ (бесплатный тариф)
- Moralis: https://admin.moralis.io/ (бесплатный тариф есть)
- Solscan: не нужен

## Примеры запуска

### EVM (ERC‑20)

Ethereum, токен USDT (пример контракта):
```bash
python app.py --chain ethereum --token 0xdAC17F958D2ee523a2206206994597C13D831ec7 --top 25 --export-csv holders_usdt.csv
```

BNB Chain (BSC), токен BUSD (пример контракта):
```bash
python app.py --chain bsc --token 0xe9e7cea3dedca5984780bafc599bd69add087d56 --top 50
```

С явным выбором провайдера Moralis (если у вас есть ключ и тариф поддерживает энндпоинт):
```bash
python app.py --chain ethereum --provider moralis --token 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --top 20
```

### Solana

```bash
python app.py --chain solana --token So11111111111111111111111111111111111111112 --top 30
```

### Несколько токенов за раз

```bash
python app.py --chain ethereum \
  --token 0xdAC17F958D2ee523a2206206994597C13D831ec7 \
  --token 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  --top 20 --sleep 0.5 --export-csv top20.csv
```

## Параметры

- `--chain` — сеть: `ethereum`, `bsc`, `polygon`, `arbitrum`, `optimism`, `avalanche`, `base`, `fantom`, `gnosis`, `solana`.
- `--token` — адрес контракта токена (EVM) или адрес токена (Solana). Можно указывать несколько раз.
- `--top` — сколько верхних кошельков показать (по умолчанию 20).
- `--exclude-contracts` — попытка исключить контракты/биржи по меткам провайдера.
- `--provider` — `auto` (по умолчанию), `covalent`, `moralis`.
- `--export-csv` — путь для сохранения CSV.
- `--sleep` — пауза между запросами (полезно при пачке токенов из‑за лимитов API).

## Вывод

- В консоли выводится таблица с колонками: `chain, token_address, rank, holder, balance, balance_formatted, holding_percent, label, source`.
- Если указан `--export-csv`, сохраняется CSV с теми же столбцами.

## Частые вопросы

- **Почему получаю ошибку по Moralis?** На бесплатных тарифах или в вашем регионе эндпоинт holders может быть недоступен. Используйте Covalent.
- **Почему среди топов адреса бирж/смарт‑контрактов?** Это нормально — крупные пулы/биржи/мосты владеют значительными объёмами. Включите `--exclude-contracts` для грубой фильтрации (если провайдер возвращает метки).
- **Хочу фильтровать биржи точнее.** Добавьте свою базу меток в коде (например, список известных кластеров/бирж) — раздел `exclude_contracts` легко расширяется.

## Лицензия

MIT. Используйте на здоровье.
