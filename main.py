def verify_url(url: str, /) -> None:
    """
    Verifies the given URL to be a correct one.
    """
    from urllib.parse import urlsplit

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

    params = urldata.query.split('&')
    spec = params[0]
    values = spec[5:].split('.')
    if len(values) != 7:
        raise ValueError(
            'incorrect spec format, it must be '
            'date_start.date_end.number_of_nights.number_of_rooms.*.hotel_id.*.number_of_adults'
            )


def main() -> None:
    from argparse import ArgumentParser

    parser = ArgumentParser(
        description='A script for getting hotel room prices from www.traveloka.com.',
        add_help=False,
        )

    parser.add_argument(
        '-h',
        '--help',
        action='help',
        help='If specified, the script shows this help message and exits.',
        )

    parser.add_argument(
        'url',
        help='URL from which hotel room prices are parsed.',
        )

    parser.add_argument(
        'output_file',
        nargs='?',
        default=None,
        help='Path to a JSON file where the result is stored. '
             'If not specified, then the result is sent to the standard output.',
        )

    args = parser.parse_args()
    verify_url(args.url)

    import json
    from parser import process_url

    result = json.dumps(process_url(args.url), ensure_ascii=False, indent=2)
    if args.output_file:
        with open(args.output_file, 'w') as f:
            f.write(result)
            f.write('\n')
    else:
        print(result)


if __name__ == '__main__':
    main()
