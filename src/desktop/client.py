import httpx


class ApiError(Exception):
    pass


class ApiClient:
    def __init__(self, base_url="http://127.0.0.1:8000", timeout=5.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method, path, **kwargs):
        url = self.base_url + path
        try:
            response = httpx.request(method, url, timeout=self.timeout, **kwargs)
        except httpx.ConnectError:
            raise ApiError(
                f"Сервер {self.base_url} недоступен. Запустите сервис, см. README."
            ) from None
        except httpx.TimeoutException:
            raise ApiError(f"Сервер не ответил за {self.timeout:.0f} с") from None
        if response.status_code >= 400:
            detail = response.json().get("detail", "")
            if isinstance(detail, list):
                detail = "неверные поля: " + ", ".join(
                    str(item["loc"][-1]) for item in detail
                )
            raise ApiError(f"Ошибка {response.status_code}: {detail}")
        return response.json()

    def health(self):
        return self._request("GET", "/health")

    def group_stats(self, name):
        return self._request("GET", f"/groups/{name}/stats")

    def top_features(self, limit=10):
        return self._request("GET", f"/features/top?limit={limit}")

    def predict(self, payload):
        return self._request("POST", "/predict", json=payload)
