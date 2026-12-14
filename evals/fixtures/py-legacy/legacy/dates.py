def parse_date(s):
    # DD/MM/YYYY
    d, m, y = s.strip().split("/")
    return int(y), int(m), int(d)
