# -*- coding: utf-8 -*-
import os
import requests
from typing import List, Dict
from .base import BaseProvider

# Документация: https://docs.moralis.io/web3-data-api
# Нужен ключ MORALIS_API_KEY. Эндпоинт владельцев: /erc20/{address}/holders (beta) или nft owners.
# У разных тарифов есть ограничения.

CHAIN_ALIASES = {
    "ethereum": "0x1",
    "polygon": "0x89",
    "bsc": "0x38",
    "arbitrum": "0xa4b1",
    "optimism": "0xa",
    "avalanche": "0xa86a",
    "fantom": "0xfa",
    "gnosis": "0x64",
    "base": "0x2105",
}

def _fmt_amount(balance: int, decimals: int) -> str:
    if decimals is None or decimals == 0:
        return str(balance)
    return f"{balance / (10**decimals):,.6f}"

class MoralisProvider(BaseProvider):
    name = "moralis"

    def __init__(self):
        self.api_key = os.getenv("MORALIS_API_KEY","").strip()
        self.base = "https://deep-index.moralis.io/api/v2.2"

    def _get(self, path: str, params=None):
        if not self.api_key:
            raise RuntimeError("Не задан MORALIS_API_KEY в .env")
        headers = {"X-API-Key": self.api_key}
        r = requests.get(self.base + path, headers=headers, params=params or {}, timeout=40)
        r.raise_for_status()
        return r.json()

    def get_top_holders(self, chain: str, token_address: str, top_n: int = 20, exclude_contracts: bool = False) -> List[Dict]:
        chain_hex = CHAIN_ALIASES.get(chain)
        if not chain_hex:
            raise RuntimeError(f"Сеть {chain} не поддерживается провайдером Moralis")

        # Beta endpoint for ERC20 holders (subject to change on Moralis side)
        # If not available for your plan, this will raise an error.
        data = self._get(f"/erc20/{token_address}/holders", params={"chain": chain_hex, "page_size": max(100, top_n)})
        # Expected shape: { "result": [ { "owner_address": "...", "balance": "...", "decimals": 18, "percentage_relative_to_total_supply": 1.23 }, ... ] }
        items = data.get("result", [])
        out = []
        for it in items[:top_n]:
            bal = it.get("balance") or 0
            decimals = it.get("decimals", 18)
            pct = it.get("percentage_relative_to_total_supply")
            label = ""  # нет меток в этом эндпоинте
            out.append({
                "address": it.get("owner_address",""),
                "balance": str(bal),
                "balance_formatted": _fmt_amount(int(bal), int(decimals)),
                "holding_percent": f"{float(pct):.4f}%" if pct is not None else "",
                "label": label,
            })

        if exclude_contracts:
            # эвристически тут нечего фильтровать — оставляем как есть
            out = out[:top_n]

        return out
