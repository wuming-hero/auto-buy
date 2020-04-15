# !/usr/bin/env python
# -*- coding: utf-8 -*-
import datetime

now = datetime.datetime.now()
off_set = datetime.timedelta(hours=1)
print((now + off_set).strftime('%Y-%m-%d %H:00:00'))
