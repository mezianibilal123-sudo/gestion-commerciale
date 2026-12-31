from datetime import datetime


def parseDate(text):
    """Accept YYYY-MM-DD or DD/MM/YYYY. Return a date, or None if invalid."""
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            pass
    return None