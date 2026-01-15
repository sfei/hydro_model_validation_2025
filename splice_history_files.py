
import sys, os
import numpy as np
import pandas as pd
import xarray as xr
import utm

# ouptut filename
out_fn = os.path.join('model_output','wy2013-wy2023-v24_minvars_merged_his.nc')

# start time (when warmup is officially done)
start_time_list = ['2012-10-01',
                   '2013-10-01',
                   '2014-10-01',
                   '2015-10-01',
                   '2016-10-01',
                   '2017-10-01',
                   '2018-10-01',
                   '2019-10-01',
                   '2020-10-01',
                   '2021-10-01',
                   '2022-10-01']
stop_time_list =  ['2013-10-01',
                   '2014-10-01',
                   '2015-10-01',
                   '2016-10-01',
                   '2017-10-01',
                   '2018-10-01',
                   '2019-10-01',
                   '2020-10-01',
                   '2021-10-01',
                   '2022-10-01',
                   '2023-10-01']

# list of model runs
mod_data_fn_list = [
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/DFM_OUTPUT_wy2013-v24/wy2013-v24_0000_20120801_000000_his.nc', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2014-v24/runs/wy2014-v24/DFM_OUTPUT_wy2014-v24/wy2014-v24_0000_20130801_000000_his.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2015-v24/runs/wy2015-v24/DFM_OUTPUT_wy2015-v24/wy2015-v24_0000_20140801_000000_his.nc', # /fortcollinsvol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2016-v24/runs/wy2016-v24/DFM_OUTPUT_wy2016-v24/wy2016-v24_0000_20150801_000000_his.nc', # /chicagovol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2017-v24/runs/wy2017-v24/DFM_OUTPUT_wy2017-v24/wy2017-v24_0000_20160801_000000_his.nc', # /chicagovol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2018-v24/runs/wy2018-v24/DFM_OUTPUT_wy2018-v24/wy2018-v24_0000_20170801_000000_his.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2019-v24/runs/wy2019-v24/DFM_OUTPUT_wy2019-v24/wy2019-v24_0000_20180801_000000_his.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2020-v24/runs/wy2020-v24/DFM_OUTPUT_wy2020-v24/wy2020-v24_0000_20190801_000000_his.nc', # /fortcollinsvol2
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2021-v24/runs/wy2021-v24/DFM_OUTPUT_wy2021-v24/wy2021-v24_0000_20200801_000000_his.nc', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2022-v24/runs/wy2022-v24/DFM_OUTPUT_wy2022-v24/wy2022-v24_0000_20210801_000000_his.nc', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2023-v24/runs/wy2023-v24/DFM_OUTPUT_wy2023-v24/wy2023-v24_0000_20220801_000000_his.nc', # /fortcollinsvol2
]

data_vars=[
 'station_id',
 'waterlevel',
 'bedlevel',
 'x_velocity',
 'y_velocity',
 'salinity',
 'temperature']

# if on windows
#if 0:
#	drive_dict = {'boisevol2' : 'W','chicagovol2' : 'T','fortcollinsvol2' : 'P'}
#	mod_data_fn_list_win = [mod_data_fn.replace('/'+mod_data_fn.split('/')[1], drive_dict[ mod_data_fn.split('/')[1]]+':') 
#                        for mod_data_fn in mod_data_fn_list]
#   mod_data_fn_list = mod_data_fn_list_win
    
print('loading datasets...')
mod_data_list = [xr.open_dataset(mod_data_fn) for mod_data_fn in mod_data_fn_list]

print('trimming in time...')
mod_data_list_trimmed = [mod_data_list[i].sel(time=slice(start_time_list[i],stop_time_list[i])) for i in range(len(mod_data_list))]

print('trimming variables...')
mod_data_list_minimal = [mod_data_list[data_vars] for mod_data_list in mod_data_list_trimmed]

print('concatenating...')
mod_data = xr.concat(mod_data_list_minimal, dim='time')

print('saving...')
mod_data.to_netcdf(out_fn)

