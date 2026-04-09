from __future__ import annotations

import json
import logging
from typing import Any
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


logger = logging.getLogger(__name__)


class RetailCRMError(Exception):
    pass


class RetailCRMClient:
    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json",
                "X-API-KEY": api_key,
            }
        )
        retry = Retry(
            total=4,
            backoff_factor=1.0,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(["GET"]),
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    @staticmethod
    def _normalize_limit(limit: int) -> int:
        allowed = {20, 50, 100}
        return limit if limit in allowed else 100

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        query = {"apiKey": self.api_key}
        if params:
            query.update(params)
        url = urljoin(self.base_url, path.lstrip("/"))
        response = self.session.request(
            method=method,
            url=url,
            params=query,
            data=data,
            timeout=self.timeout,
        )
        if not response.ok:
            raise RetailCRMError(
                f"RetailCRM request failed: {response.status_code} {response.text}"
            )

        payload = response.json()
        if payload.get("success") is False:
            raise RetailCRMError(f"RetailCRM API error: {payload}")
        return payload

    def get_orders(self, page: int, limit: int = 100) -> dict[str, Any]:
        params = {
            "page": page,
            "limit": self._normalize_limit(limit),
        }
        return self._request("GET", "/api/v5/orders", params=params)

    def find_order_by_external_id(self, external_id: str) -> dict[str, Any] | None:
        payload = self._request(
            "GET",
            "/api/v5/orders",
            params={"filter[externalIds][]": external_id, "limit": 20, "page": 1},
        )
        orders = payload.get("orders", [])
        return orders[0] if orders else None

    def create_order(self, site: str, order: dict[str, Any]) -> dict[str, Any]:
        # RetailCRM expects order in a form field and may validate by site.
        data = {"site": site, "order": json.dumps(order, ensure_ascii=False)}
        return self._request("POST", "/api/v5/orders/create", data=data)
