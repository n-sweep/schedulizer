import re
import datetime
import calendar

WEEKDAY_MAP = {
    "mo": 0, "tu": 1, "we": 2, "th": 3,
    "fr": 4, "sa": 5, "su": 6
}

MONTH_CODE_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12
}


def get_next_recurrence_date(anchor_date: datetime.date, rule: dict) -> datetime.date | None:
    freq = rule.get("frequency")
    interval = rule.get("interval", {"value": 1, "unit": None})
    every = interval["value"]

    if freq == "daily":
        return anchor_date + datetime.timedelta(days=every)
    elif freq == "weekly":
        return _get_next_weekly_date(anchor_date, every, rule.get("on", []))
    elif freq == "monthly":
        return _get_next_monthly_date(anchor_date, every, rule.get("on", []))
    elif freq == "yearly":
        return _get_next_yearly_date(anchor_date, every, rule.get("in", []), rule.get("on", []))
    elif freq == "after-completion":
        units = {i[0]: i for i in ['days', 'weeks', 'months', 'years']}
        unit = units[interval.get('unit', 'd')]
        return anchor_date + datetime.timedelta(**{unit: every})
    elif freq == "none":
        return None
    else:
        raise NotImplementedError(f"Frequency '{freq}' not supported.")


def _get_next_weekly_date(anchor_date, every, on_days):
    weekdays = [WEEKDAY_MAP[wd] for wd in on_days if wd in WEEKDAY_MAP]
    if not weekdays:
        weekdays = [anchor_date.weekday()]

    # Find the first potential date after anchor_date on a valid weekday
    candidate = anchor_date
    for i in range(1, 8):
        candidate = anchor_date + datetime.timedelta(days=i)
        if candidate.weekday() in weekdays:
            break
    else: # Should not happen if weekdays is not empty
        return None

    # Use an absolute week number from an epoch for stable interval calculations.
    # (date.toordinal() - 1) // 7 provides a stable week number.
    start_week_ord = (anchor_date.toordinal() - 1) // 7
    candidate_week_ord = (candidate.toordinal() - 1) // 7

    week_diff = candidate_week_ord - start_week_ord
    rem = week_diff % every

    if rem == 0:
        return candidate
    else:
        # Jump to the next valid week interval
        days_to_add = (every - rem) * 7
        return candidate + datetime.timedelta(days=days_to_add)


def _get_next_monthly_date(anchor_date, every, on_days):
    rule_days = on_days or [anchor_date.day]

    # 1. Check for a valid day in the current month
    days = resolve_month_days(anchor_date.year, anchor_date.month, rule_days)
    for day in days:
        if day > anchor_date.day:
            return datetime.date(anchor_date.year, anchor_date.month, day)

    # 2. If not found, start from the next month and jump by interval
    y, m = anchor_date.year, anchor_date.month

    # Safety loop for a reasonable number of intervals
    for _ in range(24):
        # Advance to the next month to start the search from
        m += 1
        if m > 12:
            m = 1
            y += 1

        # Calculate how many months away the new month is from the start
        month_diff = (y - anchor_date.year) * 12 + (m - anchor_date.month)

        # Calculate how many months to jump to get to the next valid interval
        months_to_add = (every - (month_diff % every)) % every

        m_new = m + months_to_add
        y_new = y + (m_new - 1) // 12
        m_new = (m_new - 1) % 12 + 1

        # In this valid interval month, find the first valid day
        days = resolve_month_days(y_new, m_new, rule_days)
        if days:
            return datetime.date(y_new, m_new, days[0])

        # If no valid days, set the new base for the next loop iteration
        y, m = y_new, m_new

    return None


def _get_next_yearly_date(anchor_date, every, in_months, on_days):
    months_to_check = [MONTH_CODE_MAP.get(m, m) for m in in_months] or list(range(1, 13))
    rule_days = on_days or [anchor_date.day]

    # 1. Check for a valid date in the current year
    for month in sorted(months_to_check):  # type: ignore
        if month < anchor_date.month:
            continue
        days = resolve_month_days(anchor_date.year, month, rule_days)
        for day in days:
            try:
                candidate = datetime.date(anchor_date.year, month, day)
                if candidate > anchor_date:
                    return candidate
            except ValueError:
                continue

    # 2. If not found, calculate the next valid year and find the first date
    y = anchor_date.year

    # Safety loop for a reasonable number of intervals
    for _ in range(10):
        # Advance to the next year to start the search
        y += 1

        year_diff = y - anchor_date.year
        years_to_add = (every - (year_diff % every)) % every
        y_new = y + years_to_add

        # In that valid interval year, find the first possible date
        for month in sorted(months_to_check):  # type: ignore
            days = resolve_month_days(y_new, month, rule_days)
            if days:
                try:
                    return datetime.date(y_new, month, days[0])
                except ValueError:
                    continue

        # If no valid date found, set the new base for the next loop
        y = y_new

    return None


def resolve_month_days(year, month, day_list):
    """Handles numeric days like 1, 15, 'last', and ordinal weekdays like 'last SU', '2MO'"""
    days = []
    _, last_day_of_month = calendar.monthrange(year, month)

    if not day_list: # If no 'on' days, assume day of month, but that's ambiguous. Return empty.
        return []

    for item in day_list:
        day = None
        if isinstance(item, int):
            if 1 <= item <= last_day_of_month:
                day = item
        elif item == "last":
            day = last_day_of_month
        elif isinstance(item, str):
            if item.startswith("last "):
                wd_str = item.split()[1]
                if wd_str in WEEKDAY_MAP:
                    day = last_weekday_of_month(year, month, WEEKDAY_MAP[wd_str])
            else:
                match = re.match(r'^(\d{1,2})(mo|tu|we|th|fr|sa|su)$', item)
                if match:
                    num = int(match.group(1))
                    wd_str = match.group(2)
                    day = nth_weekday_of_month(year, month, WEEKDAY_MAP[wd_str], num)
                elif item in WEEKDAY_MAP:
                    # For weekly frequency, a simple "MO" is handled elsewhere.
                    # For monthly, "MO" implies all Mondays. We'll find the first one.
                    day = nth_weekday_of_month(year, month, WEEKDAY_MAP[item], 1)

        if day is not None and 1 <= day <= last_day_of_month:
            days.append(day)

    return sorted(list(set(days)))


def nth_weekday_of_month(year, month, weekday, n):
    """Get the nth weekday (0-based) of a month (e.g., 2nd Monday)"""
    count = 0
    for day in range(1, 32):
        try:
            date = datetime.date(year, month, day)
        except ValueError:
            break
        if date.weekday() == weekday:
            count += 1
            if count == n:
                return day
    return None


def last_weekday_of_month(year, month, weekday):
    """Get the last occurrence of a weekday in the month"""
    _, last_day = calendar.monthrange(year, month)
    for day in range(last_day, 0, -1):
        date = datetime.date(year, month, day)
        if date.weekday() == weekday:
            return day
    return None
