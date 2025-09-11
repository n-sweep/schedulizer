# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: hydrogen
#       format_version: '1.3'
#       jupytext_version: 1.17.2
#   kernelspec:
#     display_name: Python3
#     language: python
#     name: Python3
# ---

# %% [markdown]
# # repetition rule parser

# %%
import importlib
from schedulizer import get_following_dates
from datetime import datetime

# %%
examples = [
    ':repeat daily every 2',
    ':repeat weekly on TH',
    ':repeat after-completion 3d',
    ':repeat after-completion 2w',
    ':repeat monthly every 2SU 4SU',
]

# %%
today = datetime.today()
get_following_dates(today, examples[2])

# %%
for example in examples:
    today = datetime.today()
    result = get_following_dates(today, example)
    if result is None:
        continue
    print(result[0].strftime('%Y-%m-%d'))

# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
