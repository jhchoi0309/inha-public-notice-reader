from __future__ import annotations

import asyncio
import logging
import ssl
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx
import truststore

from app.config import MAX_CONCURRENCY, REQUEST_TIMEOUT_SECONDS, USER_AGENT

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class FetchResult:
    url: str
    text: str
    status_code: int
    elapsed_ms: int


class Fetcher:
    def __init__(self) -> None:
        limits = httpx.Limits(
            max_connections=MAX_CONCURRENCY, max_keepalive_connections=MAX_CONCURRENCY
        )
        timeout = httpx.Timeout(REQUEST_TIMEOUT_SECONDS, connect=min(5.0, REQUEST_TIMEOUT_SECONDS))
        ssl_context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self._client = httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"},
            follow_redirects=True,
            timeout=timeout,
            limits=limits,
            verify=ssl_context,
        )
        fvt_ssl_context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        fvt_ssl_context.load_verify_locations(
            cafile=str(
                Path(__file__).resolve().parents[1] / "certs" / "thawte-tls-rsa-ca-g1.pem"
            )
        )
        self._fvt_client = httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"},
            follow_redirects=True,
            timeout=timeout,
            limits=limits,
            verify=fvt_ssl_context,
        )
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

    async def close(self) -> None:
        await asyncio.gather(self._client.aclose(), self._fvt_client.aclose())

    async def get(self, url: str, *, accept: str | None = None) -> FetchResult:
        return await self._request("GET", url, accept=accept)

    async def post_form(self, url: str, data: dict[str, str]) -> FetchResult:
        return await self._request("POST", url, data=data)

    async def _request(
        self,
        method: str,
        url: str,
        *,
        accept: str | None = None,
        data: dict[str, str] | None = None,
    ) -> FetchResult:
        async with self._semaphore:
            started = time.monotonic()
            last_error: Exception | None = None
            for attempt in range(2):
                try:
                    headers = {"Accept": accept} if accept else None
                    client = (
                        self._fvt_client
                        if urlparse(url).hostname == "fvt.inha.ac.kr"
                        else self._client
                    )
                    response = await client.request(method, url, headers=headers, data=data)
                    elapsed_ms = round((time.monotonic() - started) * 1000)
                    response.raise_for_status()
                    return FetchResult(
                        url=str(response.url),
                        text=response.text,
                        status_code=response.status_code,
                        elapsed_ms=elapsed_ms,
                    )
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_error = exc
                    if attempt == 0:
                        await asyncio.sleep(0.25)
                        continue
                    raise
            raise RuntimeError("unreachable") from last_error
