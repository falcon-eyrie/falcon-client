# -*- coding: utf-8 -*-
"""
Created on Mon Mar  7 16:17:22 2016

@author: davide
"""

import numpy as np

primary_address = "tcp://localhost:7777"
secondary_address = "tcp://localhost:7778"

speed_ticks = np.linspace(0, 30, 5)
position_ticks = np.linspace(0, 200, 10, dtype='int64')

time_history = 20 # [s]

sampling_period_true = 0.04 # [s]
second_stream_on = True
sampling_period_estim = 0.25 # [s]
