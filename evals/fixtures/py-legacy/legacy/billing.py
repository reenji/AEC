from legacy.dates import parse_date


def fiscal_year(s):
    return parse_date(s)[0]
