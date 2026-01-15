

import os, sys
import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import xarray as xr

# years 
year = np.arange(2013,2024)
ny = len(year)

# read dayflow
dayflow_fn = os.path.join('dayflow','dayflow-results-1997-2023.csv')
df = pd.read_csv(dayflow_fn)
date = pd.DatetimeIndex(df['Date']).values
SJR = df['SJR'].values * 0.0283168 # convert cfs to cms
RIO = df['RIO'].values * 0.0283168 # convert cfs to cms
OUT = df['OUT'].values * 0.0283168 # convert cfs to cms

# read freshwater inflows
fresh = xr.open_dataset(os.path.join('sfbay_potw_freshwater','sfbay_freshwater.nc'))
potw = xr.open_dataset(os.path.join('sfbay_potw_freshwater','sfbay_delta_potw.nc'))

# sum across stations
time_fresh = fresh.time.values
flow_fresh = fresh.flow_cms.values
site_fresh = fresh.station.values
nsite_fresh = len(site_fresh)
time_potw = potw.time.values
flow_potw = potw.flow.values[:,:-2].transpose()
site_potw = potw.site.values[:-2]
nsite_potw = len(site_potw)

# yearly averages
RIO_yearly = np.zeros(ny)
SJR_yearly = np.zeros(ny)
fresh_yearly = np.zeros((nsite_fresh,ny))
potw_yearly = np.zeros((nsite_potw,ny))

# average
for iy, yr in enumerate(year):

	t1 = np.datetime64('%d-10-01' % (yr-1))
	t2 = np.datetime64('%d-10-01' % yr)

	ind = np.logical_and(date>=t1, date<t2)
	RIO_yearly[iy] = np.mean(RIO[ind])
	SJR_yearly[iy] = np.mean(SJR[ind])

	ind = np.logical_and(time_fresh>=t1, time_fresh<t2)
	fresh_yearly[:,iy] = np.mean(flow_fresh[:,ind],axis=1)


	ind = np.logical_and(time_potw>=t1, time_potw<t2)
	potw_yearly[:,iy] = np.mean(flow_potw[:,ind],axis=1)

fresh_mean = fresh_yearly.mean(axis=1)
potw_mean = potw_yearly.mean(axis=1)
RIO_mean = np.mean(RIO)
SJR_mean = np.mean(SJR)

# rank
ind_fresh = np.argsort(fresh_mean)
site_sorted_fresh = site_fresh[ind_fresh][:-1]
flow_sorted_fresh = fresh_mean[ind_fresh][:-1]
ind_potw = np.argsort(potw_mean)
site_sorted_potw = site_potw[ind_potw][:-1]
flow_sorted_potw = potw_mean[ind_potw][:-1]

# plot