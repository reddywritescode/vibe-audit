from __future__ import annotations

import ipaddress
import os
import socket
from collections import deque
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

import httpx
from selectolax.parser import HTMLParser

from vibe_audit.models import Page


@dataclass
class Asset:
    url: str
    body: str
    content_type: str = ""


@dataclass
class CrawlResult:
    pages: list[Page] = field(default_factory=list)
    html: dict[str, str] = field(default_factory=dict)
    assets: list[Asset] = field(default_factory=list)
    headers: dict[str, httpx.Headers] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


class TargetUnreachable(RuntimeError):
    pass


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("invalid URL: expected http(s)://host")


def is_private_host(hostname: str) -> bool:
    try:
        ip = ipaddress.ip_address(hostname)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        pass
    try:
        resolved = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False
    for item in resolved:
        ip = ipaddress.ip_address(item[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            return True
    return False


def crawl(
    url: str,
    max_pages: int = 25,
    render: bool = False,
    allow_private: bool = False,
) -> CrawlResult:
    validate_url(url)
    parsed = urlparse(url)
    if os.getenv("VIBE_AUDIT_FIXTURE_MODE") == "1" and parsed.hostname in {
        "myapp.example",
        "secure.example",
    }:
        return fixture_crawl(url)
    if render:
        try:
            import playwright  # noqa: F401
        except ImportError as exc:
            raise ModuleNotFoundError("Playwright is not installed. Run: pip install vibe-audit[render]") from exc
    if parsed.hostname and is_private_host(parsed.hostname) and not allow_private:
        raise ValueError("private or metadata IP targets are blocked unless --allow-private is set")
    result = CrawlResult()
    seen: set[str] = set()
    queue: deque[str] = deque([url])
    origin = f"{parsed.scheme}://{parsed.netloc}"
    try:
        with httpx.Client(timeout=8.0, follow_redirects=True, headers={"User-Agent": "vibe-audit/0.1.0"}) as client:
            while queue and len(result.pages) < max_pages:
                current = queue.popleft()
                if current in seen:
                    continue
                seen.add(current)
                response = client.get(current)
                ctype = response.headers.get("content-type", "")
                result.pages.append(Page(url=str(response.url), status_code=response.status_code, content_type=ctype))
                result.headers[str(response.url)] = response.headers
                if "text/html" not in ctype:
                    continue
                html = response.text
                result.html[str(response.url)] = html
                tree = HTMLParser(html)
                for node in tree.css("a[href]"):
                    href = node.attributes.get("href", "")
                    next_url = urljoin(str(response.url), href)
                    if next_url.startswith(origin) and next_url not in seen:
                        queue.append(next_url)
                for node in tree.css("script[src]"):
                    src = urljoin(str(response.url), node.attributes.get("src", ""))
                    if src.startswith(origin):
                        asset_response = client.get(src)
                        body = asset_response.text[:500_000]
                        result.assets.append(
                            Asset(
                                url=str(asset_response.url),
                                body=body,
                                content_type=asset_response.headers.get("content-type", ""),
                            )
                        )
                        if src.endswith(".js"):
                            map_url = f"{src}.map"
                            map_response = client.get(map_url)
                            if map_response.status_code == 200:
                                result.assets.append(
                                    Asset(url=map_url, body=map_response.text[:500_000], content_type="application/json")
                                )
    except httpx.HTTPError as exc:
        raise TargetUnreachable(str(exc)) from exc
    return result


def fixture_crawl(url: str) -> CrawlResult:
    host = urlparse(url).hostname
    if host == "secure.example":
        return CrawlResult(
            pages=[Page(url=url, status_code=200, content_type="text/html")],
            html={url: "<html><head></head><body>secure</body></html>"},
            headers={
                url: httpx.Headers(
                    {
                        "content-security-policy": "default-src 'self'",
                        "x-frame-options": "DENY",
                        "access-control-allow-origin": "https://secure.example",
                    }
                )
            },
        )
    js_url = "https://myapp.example/assets/index-4f2.js"
    return CrawlResult(
        pages=[Page(url=url, status_code=200, content_type="text/html")],
        html={url: f'<html><body><script src="{js_url}"></script></body></html>'},
        assets=[
            Asset(
                url=js_url,
                content_type="application/javascript",
                body=(
                    "const stripe='" + "sk_" + "live_" + "51N7uQQvibesecureaudit1234567890';"
                    "const supabaseUrl='https://demo.supabase.co';"
                    "const supabaseAnonKey='anon-public';"
                    "window.__VIBE_AUDIT_SUPABASE_OPEN__=true;"
                    "fetch('/api/debug');"
                ),
            ),
            Asset(url=f"{js_url}.map", body='{"version":3}', content_type="application/json"),
        ],
        headers={
            url: httpx.Headers({"access-control-allow-origin": "https://myapp.example"}),
            js_url: httpx.Headers({"content-type": "application/javascript"}),
            f"{js_url}.map": httpx.Headers({"content-type": "application/json"}),
        },
    )
