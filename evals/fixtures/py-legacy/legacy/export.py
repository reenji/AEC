from legacy.dates import parse_date


def iso(s):
    return "%04d-%02d-%02d" % parse_date(s)
