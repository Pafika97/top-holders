# -*- coding: utf-8 -*-
from typing import List, Dict

class BaseProvider:
    name = "base"

    def get_top_holders(self, chain: str, token_address: str, top_n: int = 20, exclude_contracts: bool = False) -> List[Dict]:
        raise NotImplementedError
