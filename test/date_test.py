# !/usr/bin/env python
# -*- coding: utf-8 -*-
import datetime

now = datetime.datetime.now()
print(now)
off_set = datetime.timedelta(hours=1)
print(off_set)
print((now + off_set).strftime('%Y-%m-%d %H:00:00'))
