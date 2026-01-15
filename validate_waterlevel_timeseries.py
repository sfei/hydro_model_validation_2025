import sys, os
import numpy as np
import pandas as pd
import xarray as xr
import utm
from stompy import utils
import validate_timeseries


# delete stats table before proceeding?
delete_table_first = True

# Station 9415020, Name=Point Reyes, Lat=37.994200, Lon=-122.973600
# Station 9414863, Name=Richmond, Lat=37.928300, Lon=-122.400000
# Station 9414750, Name=Alameda, Lat=37.772000, Lon=-122.300300
# Station 9414523, Name=Redwood City, Lat=37.506800, Lon=-122.211900

station_info = {9415020 : {'Name' : 'Point Reyes', 
                           'Lat' : 37.994200, 
                           'Lon' : -122.973600},
                9414290 : {'Name' : 'San Francisco',
                           'Lat' : 37+48.4/60,
                           'Lon' : -(122+28.0/60)},
                9414750 : {'Name' : 'Alameda', 
                           'Lat' : 37.772000, 
                           'Lon' : -122.300300},
                9414523 : {'Name' : 'Redwood City', 
                           'Lat' : 37.506800, 
                           'Lon' : -122.211900},
                9414863 : {'Name' : 'Richmond', 
                           'Lat' : 37.928300,
                           'Lon' : -122.400000},
                9415102 : {'Name' : 'Martinez-Amorco Pier',
                           'Lat'  : 38.035,
                           'Lon'  : -122.125},
                9415144 : {'Name' : 'Port Chicago', 
                           'Lat' : 38.056000, 
                           'Lon' : -122.039500} }

var_label = 'Water Level (m)'

# min and max for figure
min_val = -2.25
max_val = 2.25

# don't let observation station be more than 500m from model station
max_dist = 2000 # usually we set this at 500m, but Point Reyes station is 1839m away

# list stations north to south, but put boundary stations at the end
stations = [9415020 ,9414290,9414750 ,9414523,9414863,9415102,9415144]


# list of model runs
run_label_list = ['wy2013-wy2023-v24']#,'wy2013-v24', 'wy2014-v24', 'wy2015-v24', 'wy2016-v24', 'wy2017-v24', 'wy2018-v24', 'wy2019-v24', 'wy2020-v24', 'wy2021-v24','wy2022-v24','wy2023-v24']
mod_data_fn_list = [os.path.join('model_output','wy2013-wy2023-v24_minvars_merged_his.nc')]#,
#      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/DFM_OUTPUT_wy2013-v24/wy2013-v24_0000_20120801_000000_his.nc', # /boisevol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2014-v24/runs/wy2014-v24/DFM_OUTPUT_wy2014-v24/wy2014-v24_0000_20130801_000000_his.nc', # /fortcollinsvol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2015-v24/runs/wy2015-v24/DFM_OUTPUT_wy2015-v24/wy2015-v24_0000_20140801_000000_his.nc', # /fortcollinsvol2
#    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2016-v24/runs/wy2016-v24/DFM_OUTPUT_wy2016-v24/wy2016-v24_0000_20150801_000000_his.nc', # /chicagovol2
#    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2017-v24/runs/wy2017-v24/DFM_OUTPUT_wy2017-v24/wy2017-v24_0000_20160801_000000_his.nc', # /chicagovol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2018-v24/runs/wy2018-v24/DFM_OUTPUT_wy2018-v24/wy2018-v24_0000_20170801_000000_his.nc', # /fortcollinsvol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2019-v24/runs/wy2019-v24/DFM_OUTPUT_wy2019-v24/wy2019-v24_0000_20180801_000000_his.nc', # /fortcollinsvol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2020-v24/runs/wy2020-v24/DFM_OUTPUT_wy2020-v24/wy2020-v24_0000_20190801_000000_his.nc', # /fortcollinsvol2
#      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2021-v24/runs/wy2021-v24/DFM_OUTPUT_wy2021-v24/wy2021-v24_0000_20200801_000000_his.nc', # /boisevol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2022-v24/runs/wy2022-v24/DFM_OUTPUT_wy2022-v24/wy2022-v24_0000_20210801_000000_his.nc', # /fortcollinsvol2
#'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2023-v24/runs/wy2023-v24/DFM_OUTPUT_wy2023-v24/wy2023-v24_0000_20220801_000000_his.nc', # /fortcollinsvol2
#]

# list of start and end times and zoom periods
start_time_list = ['%d-10-01' % yr for yr in [2012]]#[2012,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]]
stop_time_list =  ['%d-10-01' % yr for yr in [2023]]#[2023,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023]]
start_time_zoom_list = ['%d-10-01' % yr for yr in [2015]]#[2015,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]]
stop_time_zoom_list  = ['%d-10-15' % yr for yr in [2015]]#[2015,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]]

# path to observational data
obs_data_path = os.path.join('observations','noaa_waterlevel')

# path to plots and tables
plot_path = os.path.join('validation_plots', 'waterlevel')
table_path = 'validation_stats'

# table name, delte if told to
output_table_fn = os.path.join(table_path,'waterlevel_validation.csv')
if delete_table_first:
       if os.path.exists(output_table_fn):
              os.remove(output_table_fn)

# preload the model data
print('Preloading the model data ...')
data_mod_list = [xr.open_dataset(mod_data_fn) for mod_data_fn in mod_data_fn_list]

for station in stations:

       print('Station %s' % station)

       sta_label = 'NOAA %s' % station_info[station]['Name']
       data_obs = pd.read_csv(os.path.join(obs_data_path, 'noaa%d.csv' % station))
       tim_obs = data_obs['time_UTC'].values.astype('datetime64[ns]')
       val_obs = data_obs['waterlevel_m'].values
       lat_obs = station_info[station]['Lat']
       lon_obs = station_info[station]['Lon']
       x_obs, y_obs, dum1, dum2 = utm.from_latlon(lat_obs, lon_obs)

       for irun, run_label in enumerate(run_label_list):

              print('run %s' % run_label)

              # run-specific variables
              run_label = run_label_list[irun]
              mod_data_fn = mod_data_fn_list[irun]
              start_time = start_time_list[irun]
              stop_time = stop_time_list[irun]
              start_time_zoom = start_time_zoom_list[irun]
              stop_time_zoom = stop_time_zoom_list[irun]

              # output figure filename
              output_fig_fn = os.path.join(plot_path,
                              'waterlevel_validation_Station%d_Run_%s.png' % (station, run_label))

              # load model history output
              data_mod = data_mod_list[irun]
    
              # get the x,y cooridinates of the stations in the history file
              if 'time' in data_mod.station_x_coordinate.coords:
                  xy_mod=np.c_[data_mod.station_x_coordinate.isel(time=0).values,
                           data_mod.station_y_coordinate.isel(time=0).values]
              else:
                  xy_mod=np.c_[data_mod.station_x_coordinate.values,
                           data_mod.station_y_coordinate.values]
              
              # find the index of the station closest to the observation station
              dists= utils.dist( xy_mod, [x_obs,y_obs] ) 
              ixy_mod = np.argmin(dists)
              dist_mod = dists[ixy_mod]
              if dist_mod>max_dist:
                  raise Exception('Error: nearest model station is %f m away, cutoff is %f m' % (dist_mod, max_dist))
              else:
                  print('Loading model data from station located %f meters from (%f, %f)' % (dist_mod, x_obs, y_obs))
    
              # extract time and water level at this station
              tim_mod = data_mod.time.values
              val_mod = data_mod['waterlevel'][:,ixy_mod].values

              # now finally run the validation
              validate_timeseries.validate_timeseries(tim_mod, val_mod, tim_obs, val_obs,
                     start_time, stop_time, start_time_zoom, stop_time_zoom, min_val, max_val,
                     var_label, sta_label, run_label, 
                     output_fig_fn, output_table_fn, figsize=(10,3.5), dpi=100, 
                     remove_bias=True, include_tidal=False, autofmtdate=True)