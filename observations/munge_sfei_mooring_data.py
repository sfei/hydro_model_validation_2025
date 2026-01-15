
'''
start with SFEI L2 and L3 mooring data found on the SFEI google drive here:
"\1_Nutrient_Share\1_Projects\01_Monitoring\Active_FY14_Moored_Sensor\Data\Continuous Data\EXO\data\"
and clean by hand to create L4 
'''

import os, sys
import pandas as pd
import xarray as xr
import numpy as np
import matplotlib.pylab as plt

sites=['DMB','SMB','HAY','SHL','SLM']

site_file_end = {'DMB' : '@DMB.20130714.csv',
'HAY' : '@HAY.20200610.csv',
'SHL' : '@SHL.20200812.csv',
'SLM' : '@SLM.20201103.csv',
'SMB' : '@SMB.20130905.csv'}


for site in sites:

	df_salt = pd.read_csv(os.path.join('sfei_mooring', 'Salinity.Salinity_PSU%s' % site_file_end[site]), comment='#')
	df_temp = pd.read_csv(os.path.join('sfei_mooring', 'Water_Temp.T_degC%s' % site_file_end[site]), comment='#')

	time_salt = df_salt['ISO 8601 UTC'].values.astype('datetime64[ns]')
	salt = df_salt['Value'].values

	time_temp = df_temp['ISO 8601 UTC'].values.astype('datetime64[ns]')
	temp = df_temp['Value'].values

	dt_i = np.median(np.diff(time_salt))
	time_i = np.arange(np.min([time_salt[0],time_temp[0]]), np.max([time_salt[-1],time_temp[-1]])+dt_i, dt_i )

	# add nan's in the gaps for salt
	dt = np.diff(time_salt)
	igap = np.where(dt>dt_i)
	t_gap = time_salt[igap]+dt_i
	time_salt = np.concatenate([time_salt, t_gap])
	salt = np.concatenate([salt, np.nan*np.ones(len(t_gap))])
	ind = np.argsort(time_salt)
	time_salt = time_salt[ind]
	salt = salt[ind]
	salt_i = np.interp((time_i-time_i[0])/np.timedelta64(1,'m'), (time_salt-time_i[0])/np.timedelta64(1,'m'), salt, left=np.nan, right=np.nan)

	# add nan's in the gaps for temp
	dt = np.diff(time_temp)
	igap = np.where(dt>dt_i)
	t_gap = time_temp[igap]+dt_i
	time_temp = np.concatenate([time_temp, t_gap])
	temp = np.concatenate([temp, np.nan*np.ones(len(t_gap))])
	ind = np.argsort(time_temp)
	time_temp = time_temp[ind]
	temp = temp[ind]
	temp_i = np.interp((time_i-time_i[0])/np.timedelta64(1,'m'), (time_temp-time_i[0])/np.timedelta64(1,'m'), temp, left=np.nan, right=np.nan)

	# next need to put nans in the gaps
	df = pd.DataFrame(columns=['time_UTC','salt_PSU','temp_oC'])
	df['time_UTC'] = time_i
	df['salt_PSU'] = salt_i
	df['temp_oC']  = temp_i
	df.to_csv(os.path.join('sfei_mooring','%s_all_data_L4.csv' % site))






