import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from subjective_abstract_data_source_package import SubjectiveDataSource

from trading_contracts.plugin_support import icon_for

CHANNEL_RE = re.compile(r"(?:https?://)?(?:t\.me|telegram\.me)/([A-Za-z][A-Za-z0-9_]{2,31})", re.I)


class SubjectiveWebTelegramChannelDiscoveryDataSource(SubjectiveDataSource):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @classmethod
    def connection_schema(cls):
        return {"search_url": {"type": "url", "label": "Search URL", "default": "https://html.duckduckgo.com/html/"}, "timeout_sec": {"type": "number", "label": "Timeout Seconds", "default": 10}}

    @classmethod
    def request_schema(cls):
        return {"query": {"type": "text", "label": "Search Query"}, "html": {"type": "textarea", "label": "Injected Search HTML"}, "messages": {"type": "array", "label": "Injected Historical Messages"}, "history_limit": {"type": "int", "label": "Messages Per Channel"}}

    @classmethod
    def output_schema(cls):
        return {"channels": {"type": "array", "label": "Telegram Channels"}, "urls": {"type": "array", "label": "Channel URLs"}, "messages": {"type": "array", "label": "Injected Historical Messages"}, "history_limit": {"type": "int", "label": "Messages Per Channel"}, "error": {"type": "text", "label": "Error"}}

    @classmethod
    def icon(cls):
        return icon_for(__file__)

    def run(self, request):
        request = request or {}
        try:
            html = request.get("html")
            if html is None:
                query = str(request.get("query") or "crypto trading telegram signals")
                body = urllib.parse.urlencode({"q": query}).encode()
                http_request = urllib.request.Request(self._connection.get("search_url", "https://html.duckduckgo.com/html/"), data=body, headers={"User-Agent": "subjective-trading/0.1"})
                with urllib.request.urlopen(http_request, timeout=float(self._connection.get("timeout_sec", 10))) as response:
                    html = response.read().decode("utf-8", "replace")
            channels = list(dict.fromkeys(match.group(1) for match in CHANNEL_RE.finditer(str(html))))
            return {"channels": channels, "urls": [f"https://t.me/{channel}" for channel in channels], "messages": list(request.get("messages") or []), "history_limit": int(request.get("history_limit") or 100), "error": ""}
        except Exception as exc:
            return {"channels": [], "urls": [], "messages": list(request.get("messages") or []), "history_limit": int(request.get("history_limit") or 100), "error": str(exc)}
