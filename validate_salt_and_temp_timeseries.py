import sys, os
import numpy as np
import pandas as pd
import xarray as xr
import utm
import validate_timeseries

# delete stats table before proceeding?
delete_table_first = True

# stations where temperature and salinity are measured
station_info={
    #"374811122235001":dict(name='USGS Pier 17',
    #                lon=-122.3973083,
    #                lat=37.80305,
    #                depth_mbmllw=3.7),
    "11455780":dict(name='USGS Benicia Bridge (Upper)',
                    lon = -(122 + 7/60 + 32/3600),
                    lat = 38 +2/60 +42/3600,
                    elev_mab = 21.6408),
    "11455780_01":dict(name='USGS Benicia Bridge (Lower)',
                    lon = -(122 + 7/60 + 32/3600),
                    lat = 38 +2/60 +42/3600,
                    elev_mab = 5.7912),
    "11162765":dict(name='USGS San Mateo Bridge (Upper)',
                    lon=-(122 + 14/60. + 59/3600.),
                    lat=37+35/60.+4/3600.,
                    elev_mab=13.4),
                    #depth_mbmllw=1.2),# elev_mab is elevation in meters above bottom
    "11162765_01":dict(name='USGS San Mateo Bridge (Lower)',
                    lon=-(122 + 14/60. + 59/3600.),
                    lat=37+35/60.+4/3600.,
                    elev_mab=3.0),
                    #depth_mbmllw=11.6),  # elev_mab is elevation in meters above bottom
    "374938122251801":dict(name='USGS Alcatraz',
                           lon=-122.4216956,#-(122+25/60.+18/3600.), # 122.42166666666667
                           lat=37.8272224,#37+49/60.+38/3600., # 37.827222222222225
                           depth_mbmllw=1.63 ),  #elev_mab=3.3),
    "375607122264701":dict(name='USGS Richmond-San Rafael Bridge (Upper)',
                           lon=-(122+26/60.+47/3600.),
                           lat=37+56/60.+7/3600.,
                           elev_mab=9.1),
                           #depth_mbmllw=4.6),
    "375607122264701_01":dict(name='USGS Richmond-San Rafael Bridge (Lower)',
                           lon=-(122+26/60.+47/3600.),
                           lat=37+56/60.+7/3600.,
                           elev_mab=1.5 ),
                           #depth_mbmllw=12.2),
    #"11169750":dict(name='USGS Alviso Slough',
    #                lon=-(121+59/60.+54/3600.),
    #                lat=37+26/60.+24/3600.,
    #                elev_mab=[None]), 
    "373015122071000":dict(name='USGS Dumbarton Bridge (Upper)',
                           lon=-(122+7/60.+10/3600.), 
                           lat=37+30/60.+7/3600.,
                           elev_mab=7.62),
                           #depth_mbmllw=6.1),
    "373015122071000_01":dict(name='USGS Dumbarton Bridge (Lower)',
                           lon=-(122+7/60.+10/3600.), 
                           lat=37+30/60.+7/3600.,
                           elev_mab=1.22),
                           #depth_mbmllw=12.5),
    "DMB":dict(name='SFEI Dumbarton Bridge',
               lat=37.50417,
               lon=-122.11944,
               elev_mab=12.65),
               #depth_mbmllw=1.5),
    "SMB":dict(name='SFEI San Mateo Bridge',
              lat=37.58444,
              lon=-122.24889,
              elev_mab=22.25),
              #depth_mbmllw=2.7),
    "SHL":dict(name='SFEI Shoal',
               lat=37.63079,
               lon=-122.2432,
               depth_mbs=0.9), # depth_mbs = depth in meters below surface
    "HAY":dict(name='SFEI Hayward',
               lat=37.61174,
               lon=-122.2012,
               elev_mab=0.45),
               #depth_mbmllw=1.2),
    "SLM":dict(name='SFEI San Leandro Marina',
               lat=37.6742,
               lon=-122.2178,
               elev_mab=1.3)
               #depth_mbmllw=1.0)
    }

# don't let observation station be more than 500m from model station
max_dist = 500

# list stations north to south, approximately
stations = ["11455780","11455780_01",
            "375607122264701", "375607122264701_01", 
            "374938122251801", 
            "11162765", "11162765_01", 
            "373015122071000", "373015122071000_01",
            "SMB", "SHL", "HAY", "SLM", "DMB"]

# list of model runs
run_label_list = ['wy2013-wy2023-v24']#, 'wy2013-v24', 'wy2014-v24', 'wy2015-v24', 'wy2016-v24', 'wy2017-v24', 'wy2018-v24', 'wy2019-v24', 'wy2020-v24', 'wy2021-v24','wy2022-v24','wy2023-v24']
mod_data_fn_list = [os.path.join('model_output','wy2013-wy2023-v24_minvars_merged_his.nc')]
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
start_time_zoom_list = ['%d-04-01' % yr for yr in [2023]]#[2022,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023]]
stop_time_zoom_list  = ['%d-04-30' % yr for yr in [2023]]#[2022,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023]]

# stats table path
table_path = 'validation_stats'

# preload the model data
print('Preloading the model data ...')
data_mod_list = [xr.open_dataset(mod_data_fn) for mod_data_fn in mod_data_fn_list]

# loop through salt and temp
for var_mod in ['temperature', 'salinity']:

       # path to plots and tables
       plot_path = os.path.join('validation_plots', var_mod)

       # variable label, min and max value, etc
       if var_mod=='temperature':
              var_label = 'Temp. ($^o$C)'
              min_val = 7.5
              max_val = 27.5
              output_table_fn = os.path.join(table_path,'temperature_validation.csv')
       elif var_mod=='salinity':
              var_label = 'Salinity (PSU)'
              min_val = 0
              max_val = 35
              output_table_fn = os.path.join(table_path,'salinity_validation.csv')

       # delete the table if told to do so
       if delete_table_first:
              if os.path.exists(output_table_fn):
                     os.remove(output_table_fn)

       # loop through the stations
       for station in stations:

              # station label for plot
              sta_label = station_info[station]['name']

              # figure out which column of data to read from the observational data
              if var_mod=='temperature':
                     var_obs = 'temp_oC'
              elif var_mod=='salinity':
                     var_obs = 'salt_PSU'

              # the _01 tag indicates the lower elevation sensor in the USGS data csv files
              if '_01' in station:
                     var_obs = var_obs.replace('_','_01_')

              # find the path to the observational data
              if 'USGS' in sta_label:
                     obs_data_fn = os.path.join('observations',
                                                'usgs_mooring',
                                                'usgs%s.csv' % station.replace('_01',''))
              elif 'SFEI' in sta_label:
                     obs_data_fn = os.path.join('observations',
                                                'sfei_mooring',
                                                '%s_all_data_L4.csv' % station)

              # finally we can read the observational data
              data_obs = pd.read_csv(obs_data_fn)
              val_obs = data_obs[var_obs].values

              # rusty's nwis download utiltity says the times are in UTC but it really looks like
              # they're PST, so, convert PST to UTC
              tim_obs = data_obs['time_UTC'].values.astype('datetime64[ns]')
              if 'USGS' in sta_label:
                     tim_obs = tim_obs + np.timedelta64(8,'h')
              
              # get the x, y UTM coordinates of the station
              x_obs, y_obs, dum1, dum2 = utm.from_latlon(station_info[station]['lat'], 
                                                         station_info[station]['lon'])

              # get the meters above bottom or meters below surface
              if 'elev_mab' in station_info[station]:
                     mab_obs = station_info[station]['elev_mab']
                     mbs_obs=None
                     mbmllw_obs=None
              elif 'depth_mbs' in station_info[station]:
                     mbs_obs = station_info[station]['depth_mbs']
                     mab_obs = None
                     mbmllw_obs=None
              elif 'depth_mbmllw' in station_info[station]:
                     mbmllw_obs = station_info[station]['depth_mbmllw']
                     mab_obs = None
                     mbs_obs = None


              # finally, loop through the runs
              for irun, run_label in enumerate(run_label_list):

                     # print
                     print('Variable: %s, Station %s, Run %s' % (var_mod, station, run_label))

                     # get start and stop time for this run
                     start_time = start_time_list[irun]
                     stop_time = stop_time_list[irun]
                     start_time_zoom = start_time_zoom_list[irun]
                     stop_time_zoom = stop_time_zoom_list[irun]

                     # make sure there is observational data during the model time window, 
                     # at least one week, and if not, skip this run
                     ind = np.logical_and(~np.isnan(val_obs),
                           np.logical_and(tim_obs>=np.datetime64(start_time),
                                          tim_obs<=np.datetime64(stop_time)))
                     if np.sum(ind)<=84:
                            print('Less than on week of %s data found for station %s in the %s to %s time window, skipping' %
                                   (var_mod, station, start_time, stop_time))
                            continue

                     # get the model data
                     data_mod = data_mod_list[irun]

                     # extract the model data at the same meters above bottom or meters below
                     # surface as the observational data
                     tim_mod, val_mod = validate_timeseries.extract_at_x_y_mab(
                              data_mod, var_mod, x_obs, y_obs, 
                              mab_obs=mab_obs, mbs_obs=mbs_obs, mbmllw_obs=mbmllw_obs, max_dist=500)

                     # output plot
                     output_fig_fn = os.path.join(plot_path, '%s_validation_Station%s_Run_%s.png' % 
                                                  (var_mod, station, run_label))

                     # finally, make the validation plot and add stats to the table
                     validate_timeseries.validate_timeseries(tim_mod, val_mod, tim_obs, val_obs,
                            start_time, stop_time, start_time_zoom, stop_time_zoom, min_val, max_val,
                            var_label, sta_label, run_label, 
                            output_fig_fn, output_table_fn, #figsize=(8.5,6), 
                            figsize=(10,6), dpi=100, remove_bias=False, include_tidal=True,
                            autofmtdate=True)