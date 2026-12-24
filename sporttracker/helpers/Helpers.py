from urllib.parse import urlsplit

import flask_babel


def format_duration(value: int | None, include_seconds: bool = False) -> str:
    if value is None:
        return '--:--'

    hours = value // 3600
    minutes = value % 3600 // 60

    if include_seconds:
        seconds = value % 60
        return f'{hours}:{str(minutes).zfill(2)}:{str(seconds).zfill(2)}'

    return f'{hours}:{str(minutes).zfill(2)}'


def format_decimal(value: float | None, decimals: int = 1) -> str:
    format_string = f'#,##0.{"#" * (decimals - 1)}0'
    return flask_babel.format_decimal(value, format=format_string)


def is_allowed_redirect_url(url: str | None, allowedHost: str) -> bool:
    if url is None:
        return False

    url = url.strip()
    if not url:
        return False

    urlParts = urlsplit(url)
    if urlParts.scheme not in ['', 'http', 'https']:
        return False

    return urlParts.netloc == allowedHost


def format_file_size(value: int | None) -> str:
    if value is None:
        return '-'

    size = float(value)
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024 or unit == 'TB':
            if unit == 'B':
                return f'{int(size)} {unit}'
            return f'{size:.1f} {unit}'
        size /= 1024

    return f'{size:.1f} TB'


def format_percentage(previous_value: float, current_value: float) -> str:
    if previous_value == 0 and current_value == 0:
        return '0 %'

    if previous_value == 0:
        return '∞ %'

    percentage = abs(current_value - previous_value) / previous_value * 100
    return f'{int(percentage)} %'
