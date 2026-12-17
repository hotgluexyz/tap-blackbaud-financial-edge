"""SKY General Ledger read transport, paging and retries."""

import random
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests
from hotglue_singer_sdk.exceptions import FatalAPIError
from hotglue_singer_sdk.streams import RESTStream


class BlackbaudFinancialEdgeStream(RESTStream):
    """Financial Edge NXT General Ledger stream.

    Collections return ``{"count": N, "value": [...]}`` and page with
    ``limit``/``offset``; ``next_link`` is always null, so paging follows
    ``count``. Incremental streams filter with ``last_modified``.
    """

    url_base = "https://api.sky.blackbaud.com/generalledger/v1"
    records_jsonpath = "$.value[*]"
    replication_key = None
    paged = True

    @property
    def authenticator(self):
        if not hasattr(self._tap, "_blackbaud_auth"):
            authenticator_cls, endpoint = self._tap.access_token_support()
            self._tap._blackbaud_auth = authenticator_cls(self, auth_endpoint=endpoint)
        return self._tap._blackbaud_auth

    @property
    def http_headers(self):
        return {
            **super().http_headers,
            "Accept": "application/json",
            "Bb-Api-Subscription-Key": self.config["subscription_key"],
        }

    def request_decorator(self, func):
        # _request owns the bounded Retry-After-aware retry loop; avoid stacking
        # the SDK's exponential retry loop on top of it.
        return func

    def _request(self, prepared_request, context):
        for attempt in range(5):
            try:
                response = self.requests_session.send(prepared_request, timeout=60)
            except (requests.Timeout, requests.ConnectionError):
                if attempt == 4:
                    raise
                time.sleep(2**attempt + random.random())
                continue
            retryable = response.status_code == 429 or 500 <= response.status_code < 600
            if retryable and attempt < 4:
                delay = 2**attempt + random.random()
                retry_after = response.headers.get("Retry-After")
                if retry_after:
                    try:
                        delay = float(retry_after)
                    except ValueError:
                        try:
                            delay = (
                                parsedate_to_datetime(retry_after) - datetime.now(timezone.utc)
                            ).total_seconds()
                        except (TypeError, ValueError):
                            pass  # Unparseable or naive date: keep the default backoff.
                if delay <= 300:
                    time.sleep(max(0, delay))
                    continue
            if not 200 <= response.status_code < 300:
                raise FatalAPIError(
                    f"Blackbaud HTTP {response.status_code} for {self.name}: {response.text[:500]}"
                )
            return response

    def get_next_page_token(self, response, previous_token):
        if not self.paged:
            return None
        data = response.json()
        offset = (previous_token or 0) + len(data["value"])
        return offset if data["value"] and offset < data["count"] else None

    def get_url_params(self, context, next_page_token):
        params = {}
        if self.paged:
            params.update(limit=self.config.get("page_size", 500), offset=next_page_token or 0)
        if self.replication_key:
            start = self.get_starting_timestamp(context)
            if start:
                params["last_modified"] = start.isoformat()
        return params
