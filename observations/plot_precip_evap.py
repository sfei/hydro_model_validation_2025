
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import xarray as xr
import os,sys
from stompy import utils



# list of model runs
data_fn_list = [
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/precip_evap.tim', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2014-v24/runs/wy2014-v24/precip_evap.tim', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2015-v24/runs/wy2015-v24/precip_evap.tim', # /fortcollinsvol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2016-v24/runs/wy2016-v24/precip_evap.tim', # /chicagovol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2017-v24/runs/wy2017-v24/precip_evap.tim', # /chicagovol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2018-v24/runs/wy2018-v24/precip_evap.tim', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2019-v24/runs/wy2019-v24/precip_evap.tim', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2020-v24/runs/wy2020-v24/precip_evap.tim', # /fortcollinsvol2
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2021-v24/runs/wy2021-v24/precip_evap.tim', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2022-v24/runs/wy2022-v24/precip_evap.tim', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2023-v24/runs/wy2023-v24/precip_evap.tim', # /fortcollinsvol2
]
ref_time_list = [np.datetime64('%d-08-01' % yr) for yr in range(2012,2023)]
start_time_list = [np.datetime64('%d-10-01' % yr) for yr in range(2012,2023)]
stop_time_list = [np.datetime64('%d-10-01' % yr) for yr in range(2013,2024)]

# list of cimis data
cimis_fn_list = [
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2014-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2015-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2016-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /chicagovol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2017-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /chicagovol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2018-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2019-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2020-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2021-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2022-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2023-v24/sfb_dfm/sfbay_cimis/union_city-hourly.nc', # /fortcollinsvol2
]

for idata, data_fn in enumerate(data_fn_list):

      # get precip minus evap from model input files
      df = pd.read_csv(data_fn,delim_whitespace=True,names=['min','PmE'])

      time1 = ref_time_list[idata] + df['min'].values.astype('timedelta64[m]')
      PmE1 = df['PmE'].values

      ind = np.logical_and(time1>=start_time_list[idata],
                           time1< stop_time_list[idata])

      time1 = time1[ind]
      PmE1 = PmE1[ind]

      if idata==0:
            time = time1.copy()
            PmE = PmE1.copy()
      else:
            time = np.concatenate([time, time1])
            PmE = np.concatenate([PmE, PmE1])

      # get precip and evap separately from cimis data
      data=xr.open_dataset(cimis_fn_list[idata])

      temps=utils.fill_invalid(data.HlyAirTmp.values)
      temp_zscore=((temps-temps.mean()) / temps.std()).clip(-1,1)
      # score of 1 means warm temperature
      factors=np.interp(temp_zscore,
                      [-1,1],[0.7,0.6])
      data['HlyEvap']=data.HlyEto/factors

      time2 = np.array([np.datetime64(date[0:10])
               +np.timedelta64(date[11:13],'h')
               +np.timedelta64(date[13:15],'m') for date in data['Date'].values]) + np.timedelta64(8,'h')
      precip = 24*data['HlyPrecip'].values
      evap = 24*data['HlyEvap'].values

      ind = np.logical_and(time2>=start_time_list[idata],
                           time2< stop_time_list[idata])      

      time2=time2[ind]
      precip=precip[ind]
      evap=evap[ind]

      assert time1[0]==time2[0]
      assert len(time1)==len(time2)

      if idata==0:
            P = precip.copy()
            E = evap.copy()
      else:
            P = np.concatenate([P, precip])
            E = np.concatenate([E, evap])

# average onto daily
day = time.astype('datetime64[D]')
time_daily = np.unique(day)
P_daily = np.nan*np.ones(len(time_daily))
E_daily = np.nan*np.ones(len(time_daily))
PmE_daily = np.nan*np.ones(len(time_daily))
for iday in range(len(time_daily)):
      ind = day==time_daily[iday]
      P_daily[iday] = np.mean(P[ind])
      E_daily[iday] = np.mean(E[ind])
      PmE_daily[iday] = np.mean(PmE[ind])

fig, ax = plt.subplots(figsize=(6.5,2), constrained_layout=True)
#ax.plot(time, PmE, 'lightgray', linewidth=0.25, label='hourly')
ax.plot(time_daily, PmE_daily, 'k', linewidth=0.5)
ax.set_ylabel('P - 0.5 E (mm/day)')
ax.set_xlim((time[0],time[-1]))
ax.grid()
fig.savefig('precip_minus_evap.png',dpi=300)


fig, ax = plt.subplots(figsize=(6.5,2), constrained_layout=True)
ax.plot(time_daily, P_daily, 'k', linewidth=0.5, label='precipitation')
ax.plot(time_daily, -E_daily, color='grey', linewidth=0.5, label='-1 x evaporation')
ax.legend()
ax.set_ylabel('daily average\nprecipitation and\nevaporation (mm/day)')
ax.set_xlim((time[0],time[-1]))
ax.grid()
fig.savefig('precip_and_evap.png',dpi=300)