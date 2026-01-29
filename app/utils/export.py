"""Utility functions for exporting data to JSON format."""
import json
from typing import Any, Dict, List


def export_to_json(data: List[Dict[str, Any]]) -> str:
    """Export data to formatted JSON string."""
    return json.dumps(data, indent=2, ensure_ascii=False)
