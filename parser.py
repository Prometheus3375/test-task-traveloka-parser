from collections.abc import Iterator
from typing import Any
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

API_URL = 'https://www.traveloka.com/api/v2/hotel/search/rooms'


def get_room_data(url: str, /) -> dict[str, Any]:
    """
    Opens a browser to solve a captcha and intercepts an API request for getting room data.
    Returns response of the API in JSON format.
    """
    with (sync_playwright() as p, p.chromium.launch(headless=False) as browser):
        page = browser.new_page()
        page.goto(url)
        page.locator('[id="amzn-btn-verify-internal"]').wait_for(state='visible')
        # page.locator('[id="amzn-btn-verify-internal"]').wait_for(state='hidden')
        with page.expect_response(API_URL) as event_info:
            return event_info.value.json()


def apply_decimal_point(price: str, decimal_point_position: int, /) -> float:
    """
    Adds a decimal point to the given string representing a decimal value.
    """
    return float(f'{price[:-decimal_point_position]}.{price[-decimal_point_position:]}')


def parse_prices(data: dict[str, Any], /) -> tuple[str, dict[str, float]]:
    """
    Extract price information from the given object.
    """
    decimal_points = int(data['numOfDecimalPoint'])
    base = data['baseFare']
    fees = data['fees']
    taxes = data['taxes']
    total = data['totalFare']
    currencies = {base['currency'], fees['currency'], taxes['currency'], total['currency']}
    if len(currencies) > 1:
        raise ValueError(f'different currencies in one price object: {currencies}')

    prices = dict(
        base=apply_decimal_point(base['amount'], decimal_points),
        fees=apply_decimal_point(fees['amount'], decimal_points),
        taxes=apply_decimal_point(taxes['amount'], decimal_points),
        total=apply_decimal_point(total['amount'], decimal_points),
        )
    return currencies.pop(), prices


def parse_response(data: dict[str, Any], /) -> Iterator[dict[str, Any]]:
    """
    Parses API response and iterates over preset rates.
    """
    for entry in data['data']['recommendedEntries']:
        name = entry['name']
        for rate_index, room_rate in enumerate(entry['hotelRoomInventoryList'], 1):
            rate_name = room_rate['inventoryName']
            max_occupancy = int(room_rate['maxOccupancy'])
            is_breakfast_included = room_rate['isBreakfastIncluded']
            is_refundable = room_rate['isRefundable']

            original_price_object = room_rate['finalStrikethroughPrice']
            discount_price_object = room_rate['finalPrice']
            c1, original_price = parse_prices(original_price_object['totalPriceRateDisplay'])
            c2, original_price_per = parse_prices(original_price_object['perRoomPerNightDisplay'])
            c3, discount_price = parse_prices(discount_price_object['totalPriceRateDisplay'])
            c4, discount_price_per = parse_prices(discount_price_object['perRoomPerNightDisplay'])

            currencies = {c1, c2, c3, c4}
            if len(currencies) > 1:
                raise ValueError(
                    f'different currencies in room {name!r} '
                    f'with rate {rate_name!r} {rate_index}: {currencies}'
                    )

            yield dict(
                room_name=name,
                rate_name=f'{rate_index}: {rate_name}',
                number_of_guests=max_occupancy,
                has_breakfast=is_breakfast_included,
                is_refundable=is_refundable,
                currency=currencies.pop(),
                original_price=original_price,
                original_price_per_room_per_night=original_price_per,
                price=discount_price,
                price_per_room_per_night=discount_price_per,
                )


def process_url(url: str, /) -> dict[str, Any]:
    """
    Requests the given URL and returns the resulting JSON as Python dict.
    """
    urldata = urlsplit(url)
    if not (
            urldata.netloc.endswith('traveloka.com')
            and urldata.path.endswith('/hotel/detail')
            and urldata.query.startswith('spec=')
            and len(urldata.query) > 5
    ):
        raise ValueError(
            f'the given URL must be in format '
            f'"https://*.traveloka.com/*/hotel/detail?spec=*", '
            f'got {url!r}'
            )

    data = get_room_data(url)
    rates = list(parse_response(data))
    return dict(url=url, rates=rates)
