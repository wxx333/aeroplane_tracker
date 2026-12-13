"""Клиент API OpenSky Network."""

from typing import Optional

import requests

from src.api.base import AeroplaneSource, BaseAPIClient
from src.models import Aeroplane, Country


class OpenSkyClient(BaseAPIClient, AeroplaneSource):
    """Получает самолеты, находящиеся в воздухе над прямоугольником страны."""

    URL = "https://opensky-network.org/api/states/all"
    TOKEN_URL = "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"

    def __init__(
        self,
        credentials: Optional[tuple[str, str]] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        """Инициализирует клиент; без credentials запросы выполняются анонимно."""
        super().__init__(session)
        self._credentials = credentials
        self._token: Optional[str] = None

    def _headers(self) -> dict[str, str]:
        """Возвращает заголовки авторизации, при необходимости получая OAuth2-токен.

        Токен живет 30 минут, а загрузка данных занимает меньше минуты,
        поэтому он запрашивается один раз за запуск.
        """
        if self._credentials is None:
            return {}
        if self._token is None:
            client_id, client_secret = self._credentials
            data = self._request_json(
                "POST",
                self.TOKEN_URL,
                data={
                    "grant_type": "client_credentials",
                    "client_id": client_id,
                    "client_secret": client_secret,
                },
            )
            self._token = data["access_token"]
        return {"Authorization": f"Bearer {self._token}"}

    def get_aeroplanes(self, country: Country) -> list[Aeroplane]:
        """Возвращает самолеты в воздухе в пределах координат страны."""
        data = self._request_json(
            "GET",
            self.URL,
            params={
                "lamin": country.min_lat,
                "lamax": country.max_lat,
                "lomin": country.min_lon,
                "lomax": country.max_lon,
            },
            headers=self._headers(),
        )
        # Если самолетов нет, API возвращает "states": null.
        aeroplanes = (Aeroplane.from_state_vector(state) for state in data.get("states") or [])
        return [aeroplane for aeroplane in aeroplanes if not aeroplane.on_ground]
