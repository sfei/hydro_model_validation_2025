import numpy as np
import pandas as pd
import matplotlib.pylab as plt

df1=pd.read_csv('usgs11337190.csv') # jersey point
df2=pd.read_csv('usgs11455420.csv') # rio vista

days = np.arange(np.datetime64('2012-10-01'), np.datetime64('2023-10-01'), np.timedelta64(1,'D'))
time_j = df1['time_UTC'].astype('datetime64[ns]')
time_r = df2['time_UTC'].astype('datetime64[ns]')


#### first do salt

salt_j = df1['salt_PSU'].values
salt_1_j = df1['salt_01_PSU'].values
salt_r = df2['salt_PSU'].values
salt_1_r = df2['salt_01_PSU'].values

salt_j_f = np.nan*np.ones(len(days))
salt_r_f = np.nan*np.ones(len(days))
salt_1_j_f = np.nan*np.ones(len(days))
salt_1_r_f = np.nan*np.ones(len(days))
for iday in range(len(days)):

	ind = np.logical_and(time_j>=days[iday], time_j<(days[iday]+np.timedelta64(1,'D')))

	if np.any(ind):
		salt_j_f[iday] = np.nanmean(salt_j[ind]) 
		salt_1_j_f[iday] = np.nanmean(salt_1_j[ind]) 


	ind = np.logical_and(time_r>=days[iday], time_r<(days[iday]+np.timedelta64(1,'D')))

	if np.any(ind):
		salt_r_f[iday] = np.nanmean(salt_r[ind]) 
		salt_1_r_f[iday] = np.nanmean(salt_1_r[ind]) 


fig, ax = plt.subplots(2,1,figsize=(6.5,6.5),constrained_layout=True)

ax[0].plot(time_r, salt_r, color='lightgrey', label='15 min data')
ax[0].plot(time_r, salt_1_r, color='lightgrey')
ax[0].plot(days, salt_r_f, 'k', label='daily average')
ax[0].plot(days, salt_1_r_f, 'k')
ax[0].set_xlim((days[0],days[-1]))
ax[0].set_title('USGS 11455420 Sacramento River at Rio Vista')
ax[0].set_ylabel('salinity (PSU)')
ax[0].grid()
ax[0].legend()
ax[0].set_ylim((-0.2,4.6))

ax[1].plot(time_j, salt_j, color='lightgrey', label='15 min data')
ax[1].plot(time_j, salt_1_j, color='lightgrey')
ax[1].plot(days, salt_j_f, 'k', label='daily average')
ax[1].plot(days, salt_1_j_f, 'k')
ax[1].set_xlim((days[0],days[-1]))
ax[1].set_title('USGS 11337190 San Joaquin River at Jersey Point')
ax[1].set_ylabel('salinity (PSU)')
ax[1].grid()
ax[1].set_ylim((-0.2,4.6))

fig.savefig('salinity_rio_jersey.png',dpi=300)


#### then do temp

#### first do salt

temp_j = df1['temp_PSU'].values
temp_1_j = df1['temp_01_PSU'].values
temp_r = df2['temp_PSU'].values
temp_1_r = df2['temp_01_PSU'].values

temp_j_f = np.nan*np.ones(len(days))
temp_r_f = np.nan*np.ones(len(days))
temp_1_j_f = np.nan*np.ones(len(days))
temp_1_r_f = np.nan*np.ones(len(days))
for iday in range(len(days)):

	ind = np.logical_and(time_j>=days[iday], time_j<(days[iday]+np.timedelta64(1,'D')))

	if np.any(ind):
		temp_j_f[iday] = np.nanmean(temp_j[ind]) 
		temp_1_j_f[iday] = np.nanmean(temp_1_j[ind]) 


	ind = np.logical_and(time_r>=days[iday], time_r<(days[iday]+np.timedelta64(1,'D')))

	if np.any(ind):
		temp_r_f[iday] = np.nanmean(temp_r[ind]) 
		temp_1_r_f[iday] = np.nanmean(temp_1_r[ind]) 


fig, ax = plt.subplots(2,1,figsize=(6.5,6.5),constrained_layout=True)

ax[0].plot(time_r, temp_r, color='lightgrey', label='15 min data')
ax[0].plot(time_r, temp_1_r, color='lightgrey')
ax[0].plot(days, temp_r_f, 'k', label='daily average')
ax[0].plot(days, temp_1_r_f, 'k')
ax[0].set_xlim((days[0],days[-1]))
ax[0].set_title('USGS 11455420 Sacramento River at Rio Vista')
ax[0].set_ylabel('temperature ($^o$C)')
ax[0].grid()
ax[0].legend()
#ax[0].set_ylim((-0.2,4.6))

ax[1].plot(time_j, temp_j, color='lightgrey', label='15 min data')
ax[1].plot(time_j, temp_1_j, color='lightgrey')
ax[1].plot(days, temp_j_f, 'k', label='daily average')
ax[1].plot(days, temp_1_j_f, 'k')
ax[1].set_xlim((days[0],days[-1]))
ax[1].set_title('USGS 11337190 San Joaquin River at Jersey Point')
ax[1].set_ylabel('temperature ($^o$C)')
ax[1].grid()
#ax[1].set_ylim((-0.2,4.6))

fig.savefig('temperature_rio_jersey.png',dpi=300)
