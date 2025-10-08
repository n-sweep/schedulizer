# schedulizer

a task personal manager for myself and my household

## TODO

- [ ] synchronize
    - g task lists  <> planka boards
    - g task status <> planka list
        - planka cards only have a baked in "status" in the sense of "complete/incomplete" and only when there is a due date assigned
        - status is communicated instead by the list the card is in (TODO, backlog, done, etc...)
    - g tasks       <> planka cards
    - g subtasks    <> planka tasks (inside each card)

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

## integration observations

- gtasks
    - [api docs](https://developers.google.com/resources/api-libraries/documentation/tasks/v1/python/latest/index.html)
    - no access to repetition rules via api
    - levels of abstraction
        - lists
        - tasks
    - task fields
        - due
        - etag
        - hidden
        - id
        - links
        - notes
        - position
        - selfLink
        - status
        - title
        - updated
        - webViewLink
- planka 
    - [api docs](https://hwelch-fle.github.io/plankapy/interfaces/Card/?query=isDueDateCompleted#plankapy.interfaces.Card.update)
    - levels of abstraction
        - projects
        - boards
        - lists
        - cards
        - tasks
    - card fields
        - boardId
        - coverAttachmentId
        - createdAt
        - creatorUserId
        - description
        - dueDate
        - id
        - isDueDateCompleted
        - isSubscribed
        - listId
        - name
        - position
        - stopwatch
        - updatedAt
- both
    - must poll for changes; no webhooks etc...
    - equivalencies
        - planka card <> google task
        - planka task <> google subtask
        - planka list <> google task status
        - planka board <> google task list

- common fields between google tasks and planka cards
    - due/dueDate
        - common
    - id
        - unique, must be xwalked
    - position
        - ????
    - title/name
        - common probably
    - status/listId (?)
        - ????
    - notes/description
        - common
    - updated/updatedAt
        - unique, must be monitored to propagate updates

---

# **Repetition Rule DSL Specification**

## Grammar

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
