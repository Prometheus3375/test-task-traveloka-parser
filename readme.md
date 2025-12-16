A small script to get hotel room prices from [Traveloka](https://www.traveloka.com).

# Project initialization

1. Install [Python 3.14.2](https://www.python.org/downloads/release/python-3142)
   or a higher version of Python 3.14.
2. Open terminal in the root directory of this repository.
3. Initialize virtual environment in directory `.venv` and activate it according to the
   [tutorial](https://docs.python.org/3/library/venv.html).
4. Install and update necessary packages:
   1. Run `python -m pip install -U pip setuptools wheel` to update building packages.
   2. Run `pip install playwright~=1.57.0` to install Playwright.
   3. Run `playwright install chromium` to install Chromium browser for Playwright.

# Usage

Run `python -m main URL` to get a JSON with prices for available rooms
present in the given URL if any.
The script opens a browser for you to solve a captcha.
Once you solve it, the script closes the browser and delivers the result.

It is required for input URLs to be in the next format:
```
https://*.traveloka.com/*/hotel/detail?spec=date_start.date_end.number_of_nights.number_of_rooms.*.hotel_id.*.number_of_adults*
```

For example:
```bash
python -m main "https://www.traveloka.com/en-en/hotel/detail?spec=26-01-2026.28-01-2026.2.2.HOTEL.1000000401311.Cera%20Resort%20Chaam%20.2&childSpec=8"
```

You can redirect the output to a file:
```bash
python -m main "https://www.traveloka.com/en-en/hotel/detail?spec=26-01-2026.28-01-2026.2.2.HOTEL.1000000401311.Cera%20Resort%20Chaam%20.2&childSpec=8" > result.json
```

Or simply:
```bash
python -m main "https://www.traveloka.com/en-en/hotel/detail?spec=26-01-2026.28-01-2026.2.2.HOTEL.1000000401311.Cera%20Resort%20Chaam%20.2&childSpec=8" result.json
```
