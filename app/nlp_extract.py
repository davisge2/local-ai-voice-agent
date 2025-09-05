import dateparser
from datetime import timedelta

def parse_appointment(text: str, tz=None, prefer_future=True):
    settings = {"PREFER_DATES_FROM": "future" if prefer_future else "current"}
    if tz:
        settings["TIMEZONE"] = str(tz)
        settings["RETURN_AS_TIMEZONE_AWARE"] = True
    dt = dateparser.parse(text, settings=settings)
    return dt