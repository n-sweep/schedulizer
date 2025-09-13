import re

WEEKDAY_MAP = {
    "mo": 0, "tu": 1, "we": 2, "th": 3,
    "fr": 4, "sa": 5, "su": 6
}

MONTH_CODE_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "oct": 10, "nov": 11, "dec": 12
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
    month_code      ::= "JAN" | "FEB" | "MAR" | "APR" | "MAY" | "JUN" | "JUL" | "AUG" | "SEP" | "OCT" | "NOV" | "DEC"
    """

    def __init__(self, text):
        self.text = text.lower().strip()
        self.tokens = self.tokenize(self.text)
        self.pos = 0

    def tokenize(self, text):
        token_pattern = r'\b(?:repeat|every|on|in|weeks|last|none|daily|weekly|monthly|yearly|after-completion)\b|' \
                        r'\b\d{1,2}(?:mo|tu|we|th|fr|sa|su)\b|' \
                        r'\b(?:mo|tu|we|th|fr|sa|su)\b|' \
                        r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b|' \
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
            token = self.peek()
            if token == "every":
                self.next() # consume 'every'
                # Check if 'every' is followed by a day list or an interval
                next_tok = self.peek()
                if next_tok in WEEKDAY_MAP or re.match(r'^\d{1,2}(?:mo|tu|we|th|fr|sa|su)$', next_tok) or next_tok == "last":
                    result["on"] = self.parse_day_list()
                else:
                    result["interval"] = self.parse_interval()
            elif token == "on":
                self.next() # consume 'on'
                result["on"] = self.parse_day_list()
            elif token == "in":
                self.next() # consume 'in'
                result["in"] = self.parse_month_list()
            elif token == "weeks":
                self.next() # consume 'weeks'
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
        # The loop should continue as long as the next token is not a keyword that terminates a day list.
        while self.peek() and self.peek() not in ["in", "weeks", "every"]:
            tok = self.next()

            if tok == ',':
                continue

            if tok == "last":
                next_tok = self.peek()
                if next_tok in WEEKDAY_MAP:
                    day = f"last {self.next()}"
                else:
                    day = "last"
            elif re.match(r'^\d{1,2}(?:mo|tu|we|th|fr|sa|su)$', tok):
                day = tok
            elif re.match(r'^\d+$', tok):  # numeric day
                day = int(tok)
            elif tok in WEEKDAY_MAP:
                day = tok
            else:
                # We found a token that is not a day, and not a terminating keyword.
                # We have already consumed it, so we must backtrack to allow the main loop to see it.
                self.pos -= 1
                break
            days.append(day)

        if not days:
            raise SyntaxError("Day list cannot be empty.")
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
