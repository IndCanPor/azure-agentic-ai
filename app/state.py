# Simple in-memory stores for demo; replace with Cosmos DB or Postgres in prod.
from typing import Dict, Any

class _Store:
    def __init__(self):
        self._d: Dict[str, Any] = {}

    def save(self, obj: Dict[str, Any]):
        self._d[obj["id"]] = obj

    def get(self, oid: str):
        return self._d.get(oid)

    def delete(self, oid: str):
        self._d.pop(oid, None)

    def all(self):
        return list(self._d.values())

Plans = _Store()
Runs = _Store()
