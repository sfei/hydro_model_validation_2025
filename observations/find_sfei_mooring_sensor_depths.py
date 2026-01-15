
'''
find approximate depth below 
'''

import os, sys
import pandas as pd
import xarray as xr
import numpy as np
import matplotlib.pylab as plt
#sys.path.append('pytides2-0.0.5')
#from pytides2.tide import Tide

if 0:
	# use DMB, the site with the highest amplitude tides, to estimate the sensitivity to 
	# the averaging window for estimating depth below MLLW from time series of different
	# lengths
	site = 'DMB'
	df3 = pd.read_csv(os.path.join('sfei_mooring','%s_all_data_L3.csv' % site))
	time3 = df3['dt'].values.astype('datetime64[ns]') # this converts to UTC
	depth3 = df3['Depth_m'].values
	time = time3[109078:209597]
	depth = depth3[109078:209597]
	ind = ~np.isnan(depth)
	time = time[ind]
	depth = depth[ind]
	timei = np.arange(time[0],time[-1]+np.timedelta64(15,'m'),np.timedelta64(15,'m'))
	depthi = np.interp((timei-timei[0])/np.timedelta64(1,'s'),
		            (time-timei[0])/np.timedelta64(1,'s'),depth)
	time_21yr = np.arange(np.datetime64('2005-01-01'), np.datetime64('2026-01-01'), np.timedelta64(15,'m'))
	datetime_21yr = np.array([pd.Timestamp(t).to_pydatetime() for t in time_21yr])
	datetimei = np.array([pd.Timestamp(t).to_pydatetime() for t in timei])
	my_tide = Tide.decompose(depthi, datetimei)
	depth_21yr = my_tide.at(datetime_21yr)
	time_day_21yr = time_21yr.astype('datetime64[D]')
	days_21yr = np.unique(time_day_21yr)
	LLW_21yr = np.zeros(len(days_21yr))
	for iday, day in enumerate(days_21yr):
		ind = time_day_21yr==day
		LLW_21yr[iday] = np.min(depth_21yr[ind])
	ndays=iday+1
	ndays_ests = np.arange(1,101,1)
	days_19yr = np.arange(np.datetime64('2005-01-01'), np.datetime64('2026-01-01'), np.timedelta64(1,'D'))
	MLLW_ests = np.zeros((len(days_19yr), len(ndays_ests)))
	for indays, ndays_avg in enumerate(ndays_ests):
		print('ndays_avg = %d' % ndays_avg)
		MLLW = np.zeros(ndays)
		for iday in range(len(days_21yr)):
			ind = np.logical_and(days_21yr>=days_21yr[iday]-np.timedelta64(int(ndays_avg*24/2),'h'),
				              days_21yr<=days_21yr[iday]+np.timedelta64(int(ndays_avg*24/2),'h'))
			MLLW[iday] = np.mean(LLW_21yr[ind])
		ind = np.logical_and(days_21yr>=days_19yr[0], 
			              days_21yr<=days_19yr[-1])
		MLLW = MLLW[ind]
		MLLW_ests[:,indays] = MLLW.copy()
	fig,ax=plt.subplots()
	ax.plot(ndays_ests,np.sqrt(np.var(MLLW_ests,axis=0)))
	ax.set_xlabel('Averaging Period (days)')
	ax.set_ylabel('Standard Error in Estimated MLLW (m)')
	ax.set_title('Sensitivity of MLLW estimate to\naveraging window at Dumbarton Bridge')
	fig.savefig('MLLW_Sensitivity_Dumbarton.png')

sites=['DMB','SM','HAY','SLM']

for site in sites:

	print(' ')
	print('Site = %s' % site)
	print(' ')

	# load L3 depth data	
	df3 = pd.read_csv(os.path.join('sfei_mooring','%s_all_data_L3.csv' % site))
	time3 = df3['dt'].values.astype('datetime64[ns]') # this converts to UTC
	depth3 = df3['Depth_m'].values

	# chose longest continuous chunk to train pytides
	if site=='DMB':
		depth3[23478:25611] = np.nan
	elif site=='SM':
		depth3[0:109877] = np.nan
	elif site=='HAY':
		depth3[depth3<0.2] = np.nan
		depth3[73322] = np.nan
		depth3[76676:76680] = np.nan
	elif site=='SLM':
		depth3[119500:] = np.nan
		depth3[104913] = np.nan
	assert np.all(np.diff(time3)==np.median(np.diff(time3)))

	# convert time to day only
	day3 = time3.astype('datetime64[D]')

	# find the set of unique days
	day = np.unique(day3)

	# compute LLW on a daily basis, requiring all non nan
	# data for that day
	LLW = np.nan * np.ones(np.shape(day))
	for iday in range(len(day)):
		ind3 = day3==day[iday]
		igood = np.logical_and(ind3, ~np.isnan(depth3))
		if np.sum(igood)==np.sum(ind3)==96:
			LLW[iday] = np.min(depth3[igood])
	MLLW = np.nan * np.ones(np.shape(day))
	for iday in range(len(day)):
		ind3 = np.logical_and(day>=day[iday]-np.timedelta64(14,'D'),
			               day<=day[iday]+np.timedelta64(14,'D'))
		igood = np.logical_and(ind3, ~np.isnan(LLW))
		if np.sum(igood)>14:
			MLLW[iday] = np.mean(LLW[igood])

	fig, ax = plt.subplots(figsize=(8,5), constrained_layout=True)
	ax.plot(time3, depth3, linewidth=0.1)
	ax.plot(day, MLLW, linewidth=2, label='MLLW estimated from 29-day average of LLW\nmin = %0.2fm\nmax = %0.2fm\nmean = %0.2fm\nmedian = %0.2fm\nst. dev= %0.2f' % (np.nanmin(MLLW), np.nanmax(MLLW), np.nanmean(MLLW), np.nanmedian(MLLW), np.sqrt(np.nanvar(MLLW))))
	ax.legend(loc='upper left')
	ax.set_title('%s' % site)
	ax.set_ylabel('sensor depth (m)')
	fig.savefig('Depth_Below_MLLW_%s.png' % site)

	plt.close('all')