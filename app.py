#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Top Holders: показывает крупнейших держателей токенов по выбранным проектам.
Поддержка: EVM‑сети через Covalent/Moralis, Solana через Solscan.
Автор: ChatGPT (GPT-5 Thinking)
Лицензия: MIT
"""
import os
import sys
import csv
import time
import json
import argparse
from typing import List, Dict, Any, Optional

from providers.covalent_provider import CovalentProvider
from providers.moralis_provider import MoralisProvider
from providers.solscan_provider import SolscanProvider

# Простая таблица в консоли
def _format_table(rows: List[Dict[str, Any]], headers: List[str]) -> str:
    widths = [len(h) for h in headers]
    for r in rows:
        for i, h in enumerate(headers):
            widths[i] = max(widths[i], len(str(r.get(h, ""))))
    def line(sep_left="+", sep_mid="+", sep_right="+", fill="-"):
        return sep_left + sep_mid.join(fill*(w+2) for w in widths) + sep_right
    def row(vals):
        return "| " + " | ".join(str(vals.get(h, "")).ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    out = [line(), row({h:h for h in headers}), line(sep_left="+", sep_mid="+", sep_right="+", fill="-")]
    for r in rows:
        out.append(row(r))
    out.append(line())
    return "\n".join(out)

def _save_csv(rows: List[Dict[str, Any]], headers: List[str], path: str):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in rows:
            writer.writerow({h: r.get(h, "") for h in headers})

def _choose_provider(chain: str, prefer: Optional[str]=None):
    chain_l = (chain or "").lower()
    prefer_l = (prefer or "").lower()
    # Solana — сразу Solscan
    if chain_l in ("sol", "solana"):
        return SolscanProvider()
    # EVM: сначала Covalent, затем Moralis
    if prefer_l == "moralis":
        return MoralisProvider()
    return CovalentProvider()

def normalize_chain(chain: str) -> str:
    # нормализуем название сети к ожидаемому провайдером виду
    chain_l = (chain or "").lower().strip()
    aliases = {
        "eth":"ethereum","ethereum":"ethereum",
        "bsc":"bsc","bnb":"bsc","binance":"bsc",
        "polygon":"polygon","matic":"polygon",
        "arb":"arbitrum","arbitrum":"arbitrum",
        "op":"optimism","optimism":"optimism",
        "avax":"avalanche","avalanche":"avalanche",
        "fantom":"fantom","ftm":"fantom",
        "base":"base","gnosis":"gnosis",
        "sol":"solana","solana":"solana",
    }
    return aliases.get(chain_l, chain_l)

def main():
    parser = argparse.ArgumentParser(
        description="Показать крупнейших держателей выбранных токенов (топ‑N)."
    )
    parser.add_argument("--chain", required=True, help="Сеть: ethereum, bsc, polygon, arbitrum, optimism, avalanche, base, fantom, gnosis, solana и т.п.")
    parser.add_argument("--token", action="append", required=True, help="Адрес контракта токена (EVM) или адрес токена (Solana). Можно указывать несколько раз.")
    parser.add_argument("--top", type=int, default=20, help="Сколько крупнейших кошельков показать (по умолчанию 20).")
    parser.add_argument("--exclude-contracts", action="store_true", help="Исключать контракты/биржи по эвристикам провайдера (если доступно).")
    parser.add_argument("--provider", choices=["covalent","moralis","auto"], default="auto", help="Выбор источника данных (по умолчанию auto).")
    parser.add_argument("--export-csv", help="Путь к CSV файлу для сохранения результата (необязательно).")
    parser.add_argument("--sleep", type=float, default=0.0, help="Пауза (сек.) между запросами, если указываете много токенов.")
    args = parser.parse_args()

    chain = normalize_chain(args.chain)
    prefer = None if args.provider == "auto" else args.provider
    provider = _choose_provider(chain, prefer)

    all_rows: List[Dict[str, Any]] = []
    for t in args.token:
        try:
            holders = provider.get_top_holders(chain=chain, token_address=t, top_n=args.top, exclude_contracts=args.exclude_contracts)
            # каждую строку обогащаем данными о токене
            for i, h in enumerate(holders, start=1):
                row = {
                    "chain": chain,
                    "token_address": t,
                    "rank": i,
                    "holder": h.get("address",""),
                    "balance": h.get("balance",""),
                    "balance_formatted": h.get("balance_formatted",""),
                    "holding_percent": h.get("holding_percent",""),
                    "label": h.get("label",""),
                    "source": provider.name,
                }
                all_rows.append(row)
            if args.sleep > 0:
                time.sleep(args.sleep)
        except Exception as e:
            sys.stderr.write(f"[!] Ошибка для токена {t}: {e}\n")

    if not all_rows:
        print("Нет данных. Проверьте ключи API и корректность адресов токенов.")
        sys.exit(1)

    headers = ["chain","token_address","rank","holder","balance","balance_formatted","holding_percent","label","source"]
    print(_format_table(all_rows, headers))

    if args.export_csv:
        _save_csv(all_rows, headers, args.export_csv)
        print(f"\nCSV сохранён: {args.export_csv}")

if __name__ == "__main__":
    main()
