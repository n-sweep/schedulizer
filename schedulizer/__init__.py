import datetime
from schedulizer.src.parser import RepetitionRuleParser
from schedulizer.src.recur_calculator import get_next_recurrence_date


def get_following_dates(start_date: datetime.date, rule: str, n: int = 1) -> list[datetime.date] | None:
    """Combine rule parsing and next date(s) calculation"""

    parsed_rule = RepetitionRuleParser(rule).parse()
    date = start_date
    output = []

    for _ in range(n):
        result = get_next_recurrence_date(date, parsed_rule)

        if result is None:
            break

        output.append(result)
        date = result

    return output
