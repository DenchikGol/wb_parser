import json

import pandas as pd

from wildb_parcer import WBScrapper

REQUIRED_COUNTRY_OF_ORIGIN = "Россия"
WB_BRAND_URL = "https://www.wildberries.ru/brands/"


def write_json_data(data: dict | None, filename: str) -> None:
    with open(filename, "w") as f:
        if data:
            json.dump(data["products"], f, indent=4, ensure_ascii=False)


# Список нужных данных:
# • Ссылка на товар
# • Артикул
# • Название
# • Цена
# • Описание
# • Ссылки на изображения через запятую
# • Все характеристики с сохранением их структуры
# • Название селлера
# • Ссылка на селлера
# • Размеры товара через запятую
# • Остатки по товару (число)
# • Рейтинг
# • Количество отзывов


def collect_needed_info_from_json(
    data_from_main_search_page: dict,
    scrapper: WBScrapper,
    full_data_collector: list,
):
    product_article = str(data_from_main_search_page["id"])
    product_url = scrapper.get_product_url_by_article(product_article)
    personal_card_dict = scrapper.get_card_info(product_article)
    try:
        product_title = data_from_main_search_page["name"]
    except KeyError:
        product_title = "Без названия"

    try:
        product_price = data_from_main_search_page["sizes"][0]["price"]["product"] / 100
    except KeyError:
        product_price = "Нет цены"

    try:
        description = personal_card_dict["description"]
    except KeyError:
        description = "Нет описания"

    photo_count = data_from_main_search_page["pics"]
    images_urls = ",".join(
        scrapper.get_images_by_articul(
            product_article,
            photo_count,
        )
    )
    try:
        structure_string = get_options(personal_card_dict["options"])
    except KeyError:
        structure_string = "Нет характеристик"
    seller_name = data_from_main_search_page["brand"]
    seller_url = WB_BRAND_URL + str(data_from_main_search_page["brandId"])
    sizes = get_sizes(data_from_main_search_page["sizes"])
    total_quantity = data_from_main_search_page["totalQuantity"]
    rating = data_from_main_search_page["reviewRating"]
    feedbacks = data_from_main_search_page["feedbacks"]

    total_output_dict = {
        "product_url": product_url,
        "product_article": product_article,
        "product_title": product_title,
        "product_price": product_price,
        "description": description,
        "images_urls": images_urls,
        "options": structure_string,
        "seller_name": seller_name,
        "seller_url": seller_url,
        "sizes": sizes,
        "quantity": total_quantity,
        "rating": rating,
        "feedbacks": feedbacks,
    }

    full_data_collector.append(total_output_dict)

    return full_data_collector


def get_options(data: list[dict]) -> str:
    output_list = []
    for each in data:
        output_list.append(each["name"] + ": " + each["value"])
    return "\n".join(output_list)


def get_sizes(data: dict) -> str:
    output_list = []
    for each in data:
        output_list.append(each["origName"])
    return ",".join(output_list)


def save_to_exel(final_data: list) -> None:
    df = pd.DataFrame(final_data)

    filtered_df = df[
        df["options"].str.contains(
            r"Страна производства:\s*Россия", case=False, na=False, regex=True
        )
    ]

    filtered_df.to_excel("wb_origin_country_Russia.xlsx", index=False)
    df.to_excel("wb_palto.xlsx", index=False)


def main() -> None:
    scrapper = WBScrapper()
    full_card_data = scrapper.get_cards_from_search_page()
    write_json_data(full_card_data, "full_cards_data.json")
    total_cards = full_card_data["total"]

    full_info_collector = []
    i = 1
    for page in range(1, total_cards // 100 + 2):
        if page != 1:
            full_card_data = scrapper.get_cards_from_search_page(page=page)

        for product in full_card_data["products"]:
            print(f"{i} из {total_cards}")
            collect_needed_info_from_json(product, scrapper, full_info_collector)
            i += 1

    save_to_exel(full_info_collector)


def check_data():
    with open("full_cards_data.json", "r") as f:
        data = json.load(f)

    with open("card.json", "r") as f:
        card_data = json.load(f)

    for product in data[:1]:
        print(str(product["id"]))
        print(product["name"])
        print(product["sizes"][0]["price"]["product"] / 100)

    print(get_options(card_data["options"]))


if __name__ == "__main__":
    # check_data()
    main()
