from __future__ import annotations

import json


class VariableInspector:
    def __init__(self, preview_len: int = 200):
        self.preview_len = preview_len

    def parse_variables(self, payload: str) -> list[dict[str, str]]:
        if not payload:
            return []
        data = json.loads(payload)
        return [
            {
                "name": str(item.get("name", "")),
                "class_name": str(item.get("class_name", "")),
                "size": str(item.get("size", "")),
                "preview": str(item.get("preview", "")),
            }
            for item in data
        ]

    def parse_detail(self, payload: str) -> str:
        return payload or ""
