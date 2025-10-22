# -*- coding: utf-8 -*-
import os
import math
import requests
from typing import List, Dict
from .base import BaseProvider

# Примечание: нужен ключ COVALENT_API_KEY (бесплатный тариф существует).
# Документация: https://www.covalenthq.com/docs/api/

CHAIN_IDS = {
    "ethereum": 1,
    "polygon": 137,
    "bsc": 56,
    "arbitrum": 42161,
    "optimism": 10,
    "avalanche": 43114,
    "fantom": 250,
    "gnosis": 100,
    "base": 8453,
}

def _fmt_amount(balance: int, decimals: int) -> str:
    if decimals is None or decimals == 0:
        return str(balance)
    return f"{balance / (10**decimals):,.6f}"

class CovalentProvider(BaseProvider):
    name = "covalent"

    def __init__(self):
        self.api_key = os.getenv("COVALENT_API_KEY","").strip()

    def _fetch(self, url: str, params=None):
        if not self.api_key:
            raise RuntimeError("Не задан COVALENT_API_KEY в .env")
        params = dict(params or {})
        params["key"] = self.api_key
        r = requests.get(url, params=params, timeout=40)
        r.raise_for_status()
        j = r.json()
        if "data" in j:
            return j["data"]
        return j

    def get_top_holders(self, chain: str, token_address: str, top_n: int = 20, exclude_contracts: bool = False) -> List[Dict]:
        if chain not in CHAIN_IDS:
            raise RuntimeError(f"Сеть {chain} не поддерживается провайдером Covalent")
        chain_id = CHAIN_IDS[chain]

        # Попробуем v2‑эндпоинт (старый), затем v3 (новый)
        holders = None
        decimals = None
        try:
            url_v2 = f"https://api.covalenthq.com/v1/{chain_id}/tokens/{token_address}/token_holders/"
            data = self._fetch(url_v2, params={"page-size": max(100, top_n)})
            items = data.get("items", [])
            decimals = data.get("items", [{}])[0].get("contract_decimals")
            holders = items
        except Exception:
            # fallback на v3‑формат (Portfolio v2)
            url_v3 = f"https://api.covalenthq.com/v1/{chain_id}/tokens/{token_address}/token_holders_v2/"
            data = self._fetch(url_v3, params={"page-size": max(100, top_n)})
            items = data.get("items", [])
            if items:
                decimals = items[0].get("contract_decimals")
            holders = items

        if holders is None:
            return []

        out: List[Dict] = []
        # В ответе Covalent уже отсортировано по балансу убыв.
        for it in holders[:top_n]:
            addr = it.get("address") or it.get("wallet_address") or it.get("address_hash") or ""
            bal = it.get("balance") or it.get("token_balance") or 0
            contract_decimals = decimals if decimals is not None else it.get("contract_decimals", 18)
            pct = it.get("balance_quote_share") or it.get("holdings_share") or None
            label = it.get("label") or ""

            out.append({
                "address": addr,
                "balance": str(bal),
                "balance_formatted": _fmt_amount(int(bal), int(contract_decimals)),
                "holding_percent": f"{pct*100:.4f}%" if isinstance(pct, (int,float)) else "",
                "label": label,
            })

        if exclude_contracts:
            # Примитивная эвристика: фильтр адресов с label, указывающим на контракт/биржу/стейкинг
            keywords = ("contract", "exchange", "staking", "bridge", "locker", "burn")
            out = [x for x in out if not any(kw in (x.get("label","") or "").lower() for kw in keywords)]
            out = out[:top_n]

        return out
