import re
import datetime
import calendar

WEEKDAY_MAP = {
    "MO": 0, "TU": 1, "WE": 2, "TH": 3,
    "FR": 4, "SA": 5, "SU": 6
}

MONTH_CODE_MAP = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
}


class RepetitionRuleParser:
    """
    repeat_rule     ::= "repeat" frequency [every interval] [on day_list] [in month_list] [weeks week_list]
    frequency       ::= "none" | "daily" | "weekly" | "monthly" | "yearly" | "after-completion"
    interval        ::= integer [ "d" | "w" | "m" | "y" ]?
    day_list        ::= day ("," day)*
    month_list      ::= month ("," month)*
    week_list       ::= integer ("," integer)* | "last"
    day             ::= numeric_day | ordinal_weekday
    numeric_day     ::= integer | "last"
    ordinal_weekday ::= integer? weekday_name | "last" weekday_name
    weekday_name    ::= "MO" | "TU" | "WE" | "TH" | "FR" | "SA" | "SU"
    month           ::= integer | month_code
    month_code      ::= "Jan" | "Feb" | "Mar" | "Apr" | "May" | "Jun" | "Jul" | "Aug" | "Sep" | "Oct" | "Nov" | "Dec"
    """

    def __init__(self, text):
        self.text = text.strip()
        self.tokens = self.tokenize(self.text)
        self.pos = 0

    def tokenize(self, text):
        token_pattern = r'\b(?:repeat|every|on|in|weeks|last|none|daily|weekly|monthly|yearly|after-completion)\b|' \
                        r'\b(?:MO|TU|WE|TH|FR|SA|SU)\b|' \
                        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b|' \
                        r'\d+[dwmy]?|\d+|[a-zA-Z]+|,'
        tokens = re.findall(token_pattern, text)
        return [t.strip() for t in tokens if t.strip()]

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ''

    def next(self):
        tok = self.peek()
        if tok:
            self.pos += 1
        return tok

    def expect(self, expected):
        tok = self.next()
        if tok != expected:
            raise SyntaxError(f"Expected '{expected}' but got '{tok}'")
        return tok

    def parse(self):
        result = {}
        self.expect("repeat")
        result["frequency"] = self.parse_frequency()

        while self.peek():
            token = self.next()
            if token == "every":
                result["interval"] = self.parse_interval()
            elif token == "on":
                result["on"] = self.parse_day_list()
            elif token == "in":
                result["in"] = self.parse_month_list()
            elif token == "weeks":
                result["weeks"] = self.parse_week_list()
            else:
                raise SyntaxError(f"Unexpected token: {token}")
        return result

    def parse_frequency(self):
        freq = self.next()
        if freq not in {"none", "daily", "weekly", "monthly", "yearly", "after-completion"}:
            raise SyntaxError(f"Invalid frequency: {freq}")
        return freq

    def parse_interval(self):
        token = self.next()
        match = re.match(r'^(\d+)([dwmy]?)$', token)
        if not match:
            raise SyntaxError(f"Invalid interval: {token}")
        value, unit = match.groups()
        return {"value": int(value), "unit": unit or None}

    def parse_day_list(self):
        days = []
        while True:
            tok = self.next()
            if tok == "last":
                next_tok = self.peek()
                if next_tok in WEEKDAY_MAP:
                    day = f"last {self.next()}"
                else:
                    day = "last"
            elif re.match(r'^\d+$', tok):  # numeric day
                day = int(tok)
            elif tok in WEEKDAY_MAP:
                day = tok
            elif re.match(r'^\d+$', tok) and self.peek() in WEEKDAY_MAP:
                num = int(tok)
                wd = self.next()
                day = f"{num}{wd}"
            else:
                raise SyntaxError(f"Invalid day: {tok}")
            days.append(day)
            if self.peek() == ",":
                self.next()
                continue
            break
        return days

    def parse_month_list(self):
        months = []
        while True:
            tok = self.next()
            if tok in MONTH_CODE_MAP:
                months.append(tok)
            elif re.match(r'^\d+$', tok):
                months.append(int(tok))
            else:
                raise SyntaxError(f"Invalid month: {tok}")
            if self.peek() == ",":
                self.next()
                continue
            break
        return months

    def parse_week_list(self):
        tok = self.peek()
        if tok == "last":
            self.next()
            return ["last"]
        weeks = []
        while True:
            tok = self.next()
            if re.match(r'^\d+$', tok):
                weeks.append(int(tok))
            else:
                raise SyntaxError(f"Invalid week: {tok}")
            if self.peek() == ",":
                self.next()
                continue
            break
        return weeks


def get_next_date(start_date: datetime.date, rule: dict) -> datetime.date|None:
    freq = rule.get("frequency")
    interval = rule.get("interval", {"value": 1, "unit": None})
    every = interval["value"]
    unit = interval["unit"]

    if freq == "daily":
        return start_date + datetime.timedelta(days=every)

    elif freq == "weekly":
        weekdays = [WEEKDAY_MAP[wd] for wd in rule.get("on", [])]
        if not weekdays:
            # Default to same weekday
            weekdays = [start_date.weekday()]

        # Get list of upcoming days in this week + future weeks
        for i in range(1, 8 * every + 1):
            candidate = start_date + datetime.timedelta(days=i)
            if candidate.weekday() in weekdays:
                # Check interval: every N weeks
                delta_weeks = (candidate - start_date).days // 7
                if delta_weeks % every == 0:
                    return candidate

    elif freq == "monthly":
        current = start_date
        for _ in range(24):  # max 2 years of tries
            year = current.year
            month = current.month
            day_matches = rule.get("on", [])

            # Apply interval
            month += every
            while month > 12:
                month -= 12
                year += 1

            days = resolve_month_days(year, month, day_matches)
            for d in days:
                candidate = datetime.date(year, month, d)
                if candidate > start_date:
                    return candidate
            current = datetime.date(year, month, 1)

    elif freq == "yearly":
        current = start_date
        for _ in range(10):  # 10 years max search
            year = current.year + _
            months = rule.get("in", [])
            if not months:
                months = list(range(1, 13))
            else:
                months = [
                    MONTH_CODE_MAP.get(m, m) for m in months
                ]

            day_matches = rule.get("on", [])
            for m in months:
                days = resolve_month_days(year, m, day_matches)
                for d in days:
                    try:
                        candidate = datetime.date(year, m, d)
                        if candidate > start_date:
                            return candidate
                    except ValueError:
                        continue
        return None

    else:
        raise NotImplementedError(f"Frequency '{freq}' not supported.")

    return None  # No match found


def resolve_month_days(year, month, day_list):
    """Handles numeric days like 1, 15, 'last', and ordinal weekdays like 'last SU', '2MO'"""
    days = []
    _, last_day = calendar.monthrange(year, month)

    for item in day_list:
        if isinstance(item, int):
            if 1 <= item <= last_day:
                days.append(item)
        elif item == "last":
            days.append(last_day)
        elif isinstance(item, str):
            if item.startswith("last "):
                wd = WEEKDAY_MAP[item.split()[1]]
                days.append(last_weekday_of_month(year, month, wd))
            elif item[:1].isdigit():
                # e.g. '2MO'
                num = int(item[0])
                wd = WEEKDAY_MAP[item[1:]]
                days.append(nth_weekday_of_month(year, month, wd, num))
            elif item in WEEKDAY_MAP:
                # e.g. "MO"
                days.append(nth_weekday_of_month(year, month, WEEKDAY_MAP[item], 1))
    return sorted(set(days))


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

