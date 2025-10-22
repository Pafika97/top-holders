# -*- coding: utf-8 -*-
import requests
from typing import List, Dict
from .base import BaseProvider

# Публичный Solscan API (без ключа): https://public-api.solscan.io/token/holders
# Замечание: у Solscan есть лимиты; используйте аргумент --sleep при пачках токенов.

class SolscanProvider(BaseProvider):
    name = "solscan"

    def get_top_holders(self, chain: str, token_address: str, top_n: int = 20, exclude_contracts: bool = False) -> List[Dict]:
        if chain not in ("sol","solana"):
            raise RuntimeError("SolscanProvider поддерживает только Solana")
        limit = max(100, top_n)
        url = "https://public-api.solscan.io/token/holders"
        params = {"tokenAddress": token_address, "limit": limit, "offset": 0}
        r = requests.get(url, params=params, timeout=40)
        r.raise_for_status()
        items = r.json() or []
        out: List[Dict] = []
        for it in items[:top_n]:
            out.append({
                "address": it.get("owner",""),
                "balance": str(it.get("amount", "")),
                "balance_formatted": str(it.get("amount", "")),
                "holding_percent": f'{it.get("percentage","")}',
                "label": "",
            })
        if exclude_contracts:
            # без меток фильтрация затруднена; оставляем как есть
            out = out[:top_n]
        return out
