import math

SOON_DAYS = 7           # Running out soon
OVERSTOCK_DAYS = 90     # High stock
TARGET_DAYS = 30        # Target stock days when reordering


def buildInsights(report):
    days = report["days"]
    products = report["products"]
    sections = []

    def add(level, title, items, count=None):
        if items:
            sections.append({"level": level, "title": f"{title} ({count or len(items)})",
                             "items": items})

    # 1) Out of stock
    out = []
    for p in products:
        if p["qty"] <= 0:
            note = f", sold {p['sold']} in {days} days" if p["sold"] else ""
            out.append(f"{p['name']} ({p['ref']}): 0 left{note}")
    add("URGENT", "Out of stock", out)

    # 2) Running out soon
    soon = [f"{p['name']} ({p['ref']}): {p['qty']} left, about {p['coverage_days']:.0f} days of stock"
            for p in products
            if p["qty"] > 0 and p["coverage_days"] is not None and p["coverage_days"] <= SOON_DAYS]
    add("URGENT", f"Will run out within {SOON_DAYS} days", soon)

    # 3) Below minimum
    low = [f"{p['name']} ({p['ref']}): {p['qty']} left (threshold {p['threshold']})"
           for p in products if 0 < p["qty"] <= p["threshold"]]
    add("WARNING", "Below the alert threshold", low)

    # 4) Reorder suggestions
    reorder = []
    for p in products:
        target = max(math.ceil(p["avg_daily"] * TARGET_DAYS), p["threshold"])
        need = target - p["qty"]
        soonFlag = p["coverage_days"] is not None and p["coverage_days"] <= SOON_DAYS
        if need > 0 and (p["qty"] <= p["threshold"] or soonFlag):
            reorder.append(f"{p['name']} ({p['ref']}): order about {need} units "
                           f"(cost ~{need * p['buy']:.2f} DH)")
    add("ACTION", f"Suggested reorders (target: {TARGET_DAYS} days of stock)", reorder)

    # 5) Fastest moving
    moving = sorted([p for p in products if p["sold"] > 0],
                    key=lambda p: p["sold"], reverse=True)[:3]
    fast = [f"{p['name']}: {p['sold']} sold ({p['avg_daily']:.2f} per day)" for p in moving]
    add("INFO", "Fastest moving products", fast)

    # 6) Slow or no sales
    dead = [p for p in products if p["qty"] > 0 and p["sold"] == 0]
    deadItems = [f"{p['name']} ({p['ref']}): {p['qty']} units, {p['stock_value']:.2f} DH tied up"
                 for p in dead]
    if dead:
        deadItems.append(f"Total tied up: {sum(p['stock_value'] for p in dead):.2f} DH")
    add("WARNING", f"No exits in the last {days} days", deadItems, count=len(dead))

    # 7) Overstock
    over = [f"{p['name']} ({p['ref']}): {p['qty']} units = about {p['coverage_days']:.0f} days of stock"
            for p in products
            if p["coverage_days"] is not None and p["coverage_days"] > OVERSTOCK_DAYS
            and p["qty"] > p["threshold"]]
    add("INFO", f"Possible overstock (more than {OVERSTOCK_DAYS} days)", over)

    # 8) Manual edits
    adj = [f"{a['date']} - {a['name']}: {a['qty']} ({a['motif'] or 'no reason'})"
           for a in report["adjustments"]]
    add("WARNING", "Manual stock adjustments", adj)

    return sections


# Turn results into readable text
def insightsToText(report, sections):
    t = report["totals"]
    lines = [f"Period: last {report['days']} days",
             f"Products: {t['products']} | Units in stock: {t['units']} | "
             f"Stock value: {t['value']:.2f} DH",
             f"Entries: {t['entries']} | Exits: {t['exits']} | Adjustments: {t['adjustments']}",
             ""]
    if not sections:
        lines.append("Nothing needs attention.")
    for s in sections:
        lines.append(f"[{s['level']}] {s['title']}")
        lines.extend(f"  - {item}" for item in s["items"])
        lines.append("")
    return "\n".join(lines).strip()