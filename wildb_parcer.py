import logging
import time

import requests

from get_token_for_wb import get_current_token, get_token

logger = logging.getLogger()

WILDBERRIES = {
    "url_for_token": "https://www.wildberries.ru/",
    "needed_cookie": "x_wbaas_token",
    "url_for_search": "https://www.wildberries.ru/__internal/u-search/exactmatch/ru/common/v18/search",
    "search_request": "пальто из натуральной шерсти",
    "card_info_url": "https://ekt-basket-cdn-06bl.geobasket.ru/",
}

HEADERS = {
    "accept": "*/*",
    "accept-language": "ru,en;q=0.9",
    "cache-control": "no-cache",
    "dnt": "1",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://www.wildberries.ru/catalog/0/search.aspx?search=%D0%BF%D0%B0%D0%BB%D1%8C%D1%82%D0%BE%20%D0%B8%D0%B7%20%D0%BD%D0%B0%D1%82%D1%83%D1%80%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE%D0%B9%20%D1%88%D0%B5%D1%80%D1%81%D1%82%D0%B8",
    "sec-ch-ua": '"Chromium";v="142", "YaBrowser";v="25.12", "Not_A Brand";v="99", "Yowser";v="2.5"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 YaBrowser/25.12.0.0 Safari/537.36",
    "x-requested-with": "XMLHttpRequest",
    "x-spa-version": "13.24.13",
    "x-userid": "0",
}


WB_PARAMS = {
    "ab_testing": "false",
    "appType": "1",
    "curr": "rub",
    "dest": "-1581744",
    "hide_vflags": "4294967296",
    "inheritFilters": "false",
    "lang": "ru",
    "query": WILDBERRIES["search_request"],
    "resultset": "catalog",
    "sort": "popular",
    "spp": "30",
    "suppressSpellcheck": "false",
}


class WBScrapper:
    def __init__(self, token: str = get_current_token()) -> None:
        self.token = token
        self.search_request = WILDBERRIES["search_request"]
        self.cookies = {WILDBERRIES["needed_cookie"]: self.token}
        self.retries = 3
        self.standart_waiting_time = 5

    def _update_token(self) -> str:
        ua = HEADERS["user-agent"]
        url = WILDBERRIES["url_for_token"]
        nc = WILDBERRIES["needed_cookie"]
        return get_token(ua, url, nc)

    def get_cards_from_search_page(self, page: int = 1) -> dict:
        if self.token == "":
            logger.error("Проверь получение токена, что-то там не то.")
            self.token = self._update_token()
        params = WB_PARAMS
        params["page"] = str(page)
        return self._get_request_for_json_response(
            url=WILDBERRIES["url_for_search"],
            params=params,
            cookies=self.cookies,
            headers=HEADERS,
        )

    def get_card_info(self, articul: str):
        first_articul_split, second_articul_split = self._split_articule_to_pieces(
            articul
        )
        combined_url_for_card = (
            WILDBERRIES["card_info_url"]
            + f"vol{articul[:first_articul_split]}/part{articul[:second_articul_split]}/{articul}/"
            + "info/ru/card.json"
        )

        return self._get_request_for_json_response(
            url=combined_url_for_card,
            headers=HEADERS,
        )

    def get_images_by_articul(self, articul: str, photo_count: int):
        list_of_image_urls = []
        first_articul_split, second_articul_split = self._split_articule_to_pieces(
            articul
        )

        for i in range(1, photo_count + 1):
            url = (
                WILDBERRIES["card_info_url"]
                + f"vol{articul[:first_articul_split]}/part{articul[:second_articul_split]}/{articul}/"
                + f"images/big/{i}.webp"
            )
            list_of_image_urls.append(url)

        return list_of_image_urls

    #  https://www.wildberries.ru/catalog/245472202/detail.aspx
    def get_product_url_by_article(self, article: str) -> str:
        url = WILDBERRIES["url_for_token"] + f"catalog/{article}/detail.aspx"
        return url

    def _split_articule_to_pieces(self, articul: str) -> tuple[int, int]:
        full_articul_len = len(articul)
        second_articul_split = full_articul_len - 3
        first_articul_split = second_articul_split - 2
        return first_articul_split, second_articul_split

    def _get_request_for_json_response(self, url: str, **kwargs) -> dict:
        try:
            for _ in range(self.retries):
                response = requests.get(
                    url=url,
                    **kwargs,
                )
                if response.status_code == 498:
                    self.token = self._update_token()
                    self.cookies.update({WILDBERRIES["needed_cookie"]: self.token})
                    continue

                if response.status_code == 524:
                    time.sleep(self.standart_waiting_time)
                    continue

                if response.status_code != 200:
                    logger.warning(f"Неожиданный status_code: {response.status_code}")
                    logger.warning(url)

                return response.json()
        except Exception as e:
            logger.error(f"Сломался запрос бро, почини {url}", exc_info=e)

        return {}
