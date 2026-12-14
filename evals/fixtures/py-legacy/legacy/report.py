from legacy.dates import parse_date


def month_label(s):
    y, m, d = parse_date(s)
    return "%02d/%d" % (m, y)
