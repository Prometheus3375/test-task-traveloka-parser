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
