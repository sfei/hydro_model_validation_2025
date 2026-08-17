

import os, sys
import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import xarray as xr

# read dayflow
dayflow_fn = os.path.join('dayflow','dayflow-results-1997-2023.csv')
df = pd.read_csv(dayflow_fn)
date = pd.DatetimeIndex(df['Date']).values
RIO = df['RIO'].values * 0.0283168 # convert cfs to cms
OUT = df['OUT'].values * 0.0283168 # convert cfs to cms

# read nwis rio vista to confirm dayflow units is cfs
nwis_fn = os.path.join('dayflow','nwis_riovista.txt')
df1 = pd.read_csv(nwis_fn,sep='\t',comment='#',names=['agency','station','datetime','flow_cfs','qaqc'])
date1 = df1['datetime'].astype('datetime64[ns]')
flow1 = df1['flow_cfs'] * 0.0283168 # convert cfs to cms

# read south bay tribs from nwis
nwis_fn = os.path.join('dayflow','nwis_alameda.txt')
df = pd.read_csv(nwis_fn,sep='\t',comment='#',names=['agency','station','datetime','flow_cfs','qaqc'])
date_alameda = df['datetime'].astype('datetime64[ns]')
flow_alameda = df['flow_cfs'] * 0.0283168 # convert cfs to cms
nwis_fn = os.path.join('dayflow','nwis_guadalupe.txt')
df = pd.read_csv(nwis_fn,sep='\t',comment='#',names=['agency','station','datetime','flow_cfs','qaqc'])
date_guadalupe = df['datetime'].astype('datetime64[ns]')
flow_guadalupe = df['flow_cfs'] * 0.0283168 # convert cfs to cms

# read freshwater inflows
fresh = xr.open_dataset(os.path.join('sfbay_potw_freshwater','sfbay_freshwater.nc'))
potw = xr.open_dataset(os.path.join('sfbay_potw_freshwater','sfbay_delta_potw.nc'))

# sum across stations
time_fresh = fresh.time.values
flow_fresh = fresh.flow_cms.values.sum(axis=0)
time_potw = potw.time.values
flow_potw = potw.flow.values[:,:-2].sum(axis=1)

# take subset in time
ind = np.logical_and(date>=np.datetime64('2012-10-01'),
	                 date<=np.datetime64('2023-10-01'))
date=date[ind]
OUT = OUT[ind]

# plot
fig, ax = plt.subplots(3,1,figsize=(6.5,6),constrained_layout=True)
ax[0].plot(date, OUT,'k')
ax[0].set_xlim((date[0],date[-1]))
ax[0].set_ylabel('Delta Outflow (m$^3$/s)')
ax[0].grid()
ax[1].plot(date_guadalupe, flow_guadalupe,'k')
ax[1].set_xlim((date[0],date[-1]))
ax[1].set_ylabel('Guadalupe Flow (m$^3$/s)')
ax[1].grid()
ax[2].plot(date_alameda, flow_alameda,'k')
ax[2].set_xlim((date[0],date[-1]))
ax[2].set_ylabel('Alameda Flow (m$^3$/s)')
ax[2].grid()
fig.savefig(os.path.join('dayflow','Delta_Guadalupe_Alameda_Flow.png'),dpi=300)


fig, ax = plt.subplots(figsize=(6.5,2),constrained_layout=True)
ax.plot(date, OUT,'k')
ax.set_xlim((date[0],date[-1]))
ax.set_ylabel('Delta Outflow (m$^3$/s)')
ax.grid()
fig.savefig(os.path.join('dayflow','Delta_Outflow.png'),dpi=300)


fig, ax = plt.subplots(3,1,figsize=(6.5,4),constrained_layout=True)
ax[0].plot(date, OUT,'k', label='Delta')
ax[1].plot(time_fresh, flow_fresh, 'k', label='Minor Tributaries')
ax[2].plot(time_potw, flow_potw, 'k', label='Point Sources')
ax[2].set_ylim((0,42))
for ax1 in ax:
	ax1.set_xlim((date[0],date[-1]))
	ax1.set_ylabel('Flow (m$^3$/s)')
	ax1.grid()
	#ax1.legend()
ax[0].set_ylabel('Delta\nFlow (m$^3$/s)')
ax[1].set_ylabel('Small Tributary\nFlow (m$^3$/s)')
ax[2].set_ylabel('Point Source\nFlow (m$^3$/s)')
fig.savefig('Delta_Trib_POTW_Flow.png',dpi=300)

fig, ax = plt.subplots(figsize=(6.5,3.25), constrained_layout=True)
ax.semilogy(date, OUT,'lightgray',linewidth=2, label='Delta')
ax.semilogy(time_fresh, flow_fresh, 'grey', linewidth=0.5, label='Small Tributaries')
ax.semilogy(time_potw, flow_potw, 'k', label='Point Sources')
ax.set_xlim((date[0],date[-1]))
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1))
ax.grid()
ax.set_ylabel('Flow (m$^3$/s)')
fig.savefig('Delta_Trib_POTW_Flow_Log.png',dpi=300)