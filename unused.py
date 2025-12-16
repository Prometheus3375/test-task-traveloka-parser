from datetime import date
from typing import Any
from urllib.parse import unquote, urlsplit

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) " \
             "Chrome/143.0.0.0 Safari/537.36"


def make_data(url: str, /) -> dict[str, Any]:
    result = urlsplit(url)
    if not (result.netloc.endswith('traveloka.com') and result.path == '/en-en/hotel/detail'):
        raise ValueError

    if not result.query.startswith('spec='):
        raise ValueError

    spec, _, child_spec = result.query.partition('&')
    values = spec[5:].split('.')
    date_start = date.strptime(values[0], '%d-%m-%Y')
    date_end = date.strptime(values[1], '%d-%m-%Y')
    num_nights = int(values[2])
    num_rooms = int(values[3])
    hotel_id = values[5]
    keyword = unquote(values[6])
    num_adults = int(values[7])
    if child_spec:
        child_spec = unquote(child_spec[10:])
        child_ages = list(map(int, child_spec.split(',')))
    else:
        child_ages = []

    return {
        "clientInterface": "desktop",
        "fields":          [],
        "data":            {
            "ccGuaranteeOptions":          {
                "ccInfoPreferences":             ["CC_TOKEN", "CC_FULL_INFO"],
                "ccGuaranteeRequirementOptions": ["CC_GUARANTEE"]
                },
            "checkInDate":                 {
                "day":   str(date_start.day),
                "month": str(date_start.month),
                "year":  str(date_start.year),
                },
            "checkOutDate":                {
                "day":   str(date_end.day),
                "month": str(date_end.month),
                "year":  str(date_end.year),
                },
            "contexts":                    {
                "hotelDetailURL":          url,
                "bookingId":               None,
                "sourceIdentifier":        "HOTEL_DETAIL",
                "shouldDisplayAllRooms":   False,
                "marketingContextCapsule": {
                    "referrer_url":      url,
                    "page_full_url":     url,
                    "client_user_agent": USER_AGENT,
                    }
                },
            "currency":                    "USD",
            "hasPromoLabel":               False,
            "hotelId":                     hotel_id,
            "isExtraBedIncluded":          True,
            "isJustLogin":                 False,
            "isReschedule":                False,
            "labelContext":                {},
            "monitoringSpec":              {"referrer": url, "lastKeyword": keyword},
            "numInfants":                  0,
            "numOfNights":                 num_nights,
            "numAdults":                   num_adults,
            "numRooms":                    num_rooms,
            "numChildren":                 len(child_ages),
            "childAges":                   child_ages,
            "preview":                     False,
            "prevSearchId":                "undefined",
            "rateTypes":                   ["PAY_NOW", "PAY_AT_PROPERTY"],
            "supportedRoomHighlightTypes": ["ROOM"],
            # "tid":                         "",
            },
        }
