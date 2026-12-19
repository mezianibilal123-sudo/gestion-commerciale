from datetime import datetime, timedelta
#---> Period Labels
PERIOD_LABELS = ["All time", "Today", "Last 7 days", "Last 30 days", "This month", "This year"]


def periodStart(label):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    if label == "Today":
        return today
    if label == "Last 7 days":
        return today - timedelta(days=6)         
    if label == "Last 30 days":
        return today - timedelta(days=29)
    if label == "This month":
        return today.replace(day=1)
    if label == "This year":
        return today.replace(month=1, day=1)
    return None

#--> return a normalized date string from this form 12/3/2023 to this format: 2023-03-12
def normalizeDate(text):
    parts = text.split("/")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        day, month, year = parts
        return f"{year}-{int(month):02d}-{int(day):02d}"
    return text