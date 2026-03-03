import logging
import time

from seleniumbase import Driver

logger = logging.getLogger()

BASIC_CURRENT_TOKEN_FILENAME = "current_token.txt"


def get_token(user_agent: str, url: str, needed_cookie: str, retries: int = 5) -> str:
    driver = Driver(
        uc=True,
        headless=True,
        agent=user_agent,
    )
    try:
        driver.open(url)
        for i in range(retries):
            time.sleep(5)
            cookies = driver.execute_cdp_cmd("Network.getAllCookies", {})

            for cookie in cookies["cookies"]:
                if cookie["name"] == needed_cookie:
                    token = cookie["value"]
                    write_current_token_to_file(token)
                    return token
    except Exception as e:
        logger.error(
            "Проверь сайт, не можем получить токен, что-то поменялось.",
            exc_info=e,
        )
        raise Exception("Смотри логи бро")
    finally:
        driver.close()
    return ""


def get_current_token(filename: str = BASIC_CURRENT_TOKEN_FILENAME) -> str:
    with open(filename) as f:
        token = f.readline()

    return token


def write_current_token_to_file(
    token: str,
    filename: str = BASIC_CURRENT_TOKEN_FILENAME,
) -> None:
    with open(filename) as f:
        f.write(token)
