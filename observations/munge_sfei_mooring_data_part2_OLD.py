
'''
start with SFEI L2 and L3 mooring data found on the SFEI google drive here:
"\1_Nutrient_Share\1_Projects\01_Monitoring\Active_FY14_Moored_Sensor\Data\Continuous Data\EXO\data\"
and clean by hand to create L4 
'''

import os, sys
import pandas as pd
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt

sites=['DMB','SM','HAY','SHL','SLM']


for site in sites:

	df = pd.read_csv(os.path.join('sfei_mooring','%s_all_data_L4.csv' % site))

	time = df['time_UTC'].values.astype('datetime64[ns]')
	temp = df['temp_oC'].values

	time_day = time.astype('datetime64[D]')

	days = np.unique(time_day)
	ndays = len(days)
	max_temp_hour = np.nan*np.ones(ndays)
	max_temp_time = np.nan*np.ones(ndays)
	max_temp_temp = np.nan*np.ones(ndays)

	time_hour = (time - time_day)/np.timedelta64(1,'h') 

	npts_max = 24*4 # max number of points in a day, assuming 15 min timestep

	for iday, day in enumerate(days):
		ind = time_day == day

		if not np.any(np.isnan(temp[ind])):

			time_1 = time[ind]
			temp_1 = temp[ind]
			hour_1 = time_hour[ind]

			imax = np.argmax(temp_1)

			max_temp_temp[iday] = temp_1[imax]
			max_temp_hour[iday] = hour_1[imax]
			max_temp_time[iday] = (time_1[imax]-time[0])/np.timedelta64(1,'h')
	sys.exit()

