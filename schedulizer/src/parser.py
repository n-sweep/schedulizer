import re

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
                        r'\b\d{1,2}(?:MO|TU|WE|TH|FR|SA|SU)\b|' \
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

        if result['frequency'] == "after-completion":
            result["interval"] = self.parse_interval()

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
            elif re.match(r'^\d{1,2}(?:MO|TU|WE|TH|FR|SA|SU)$', tok):
                day = tok
            elif re.match(r'^\d+$', tok):  # numeric day
                day = int(tok)
            elif tok in WEEKDAY_MAP:
                day = tok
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
