# schedulizer

a task personal manager for myself and my household

## primary dependencies

- [planka](http://truenas.tail08e7b1.ts.net:30034/login)
- google calendar
- google tasks
- streamlit?

## what do we need from tick tick?

- advanced tast recurrence rules - ticktick does this well
    - for example:
        - every nth and mth Tuesday of the month
        - n days from last checked off
- lists on ticktick are just boards on planka
- habits can probably be emulated with a label
- today / tomorrow / next n days view
    - if this isn't built in, it may be emulatable with automated labels

---

# **Repetition Rule DSL Specification**

## Grammar

    repeat_rule ::= "repeat" frequency [every interval] [on day_list] [in month_list] [weeks week_list]
    frequency   ::= "none" | "daily" | "weekly" | "monthly" | "yearly" | "after-completion"
    interval    ::= integer [ "d" | "w" | "m" | "y" ]?
    day_list    ::= day ("," day)*
    month_list  ::= month ("," month)*
    week_list   ::= integer ("," integer)* | "last"
    day         ::= numeric_day | ordinal_weekday
    numeric_day ::= integer | "last"
    ordinal_weekday ::= integer? weekday_name | "last" weekday_name
    weekday_name ::= "MO" | "TU" | "WE" | "TH" | "FR" | "SA" | "SU"
    month       ::= integer | month_code
    month_code  ::= "JAN" | "FEB" | "MAR" | "APR" | "MAY" | "JUN" | "JUL" | "AUG" | "SEP" | "OCT" | "NOV" | "DEC"
