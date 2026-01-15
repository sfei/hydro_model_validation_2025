import numpy as np
import netCDF4 as nc
import matplotlib.pyplot as plt
from stompy.utils import model_skill
from stompy.utils import rotate_to_principal,principal_theta, rot
from stompy.spatial import proj_utils
import os, sys

import validate_timeseries

# delete stats table before proceeding?
delete_table_first = True

## 
ll_to_utm = proj_utils.mapper('WGS84','EPSG:26910')
utm_to_ll = proj_utils.mapper('EPSG:26910','WGS84')

coastal_adcps = ["SFB1201-2012.nc", "SFB1220-2012.nc", "SFB1221-2012.nc", "SFB1222-2012.nc",
         "SFB1223-2012.nc"]
central_adcps = ["SFB1202-2012.nc", "SFB1203-2012.nc", "SFB1204-2012.nc", "SFB1205-2012.nc", 
         "SFB1206-2012.nc", "SFB1207-2012.nc", "SFB1208-2012.nc", "SFB1209-2012.nc",
         "SFB1210-2012.nc", "SFB1211-2012.nc", "SFB1212-2012.nc", "SFB1213-2012.nc",
         "SFB1214-2012.nc", "SFB1215-2012.nc", "SFB1216-2012.nc", "SFB1217-2012.nc",
         "SFB1218-2012.nc", "SFB1219-2012.nc", "SFB1309-2013.nc", "SFB1310-2013.nc",
         "SFB1311-2013.nc", "SFB1312-2013.nc"]
south_adcps = ["SFB1301-2013.nc", "SFB1302-2013.nc", "SFB1304-2013.nc", "SFB1305-2013.nc", 
           "SFB1306-2013.nc", "SFB1307-2013.nc", "SFB1308-2013.nc"]
north_adcps = ["SFB1313-2013.nc", "SFB1314-2013.nc", "SFB1315-2013.nc", "SFB1316-2013.nc",
           "SFB1317-2013.nc", "SFB1318-2013.nc", "SFB1319-2013.nc", "SFB1320-2013.nc",
           "SFB1322-2013.nc", "SFB1323-2013.nc", "SFB1324-2013.nc", "SFB1325-2013.nc",
           "SFB1326-2013.nc", "SFB1327-2013.nc", "SFB1328-2013.nc", "SFB1329-2013.nc",
           "SFB1330-2013.nc", "SFB1331-2013.nc", "SFB1332-2013.nc"]

adcp_files =south_adcps+central_adcps+coastal_adcps+north_adcps

# list of model runs
run_label = 'wy2013-v24'
mod_data_fn = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/DFM_OUTPUT_wy2013-v24/wy2013-v24_0000_20120801_000000_his.nc'

# stats table path
table_path = 'validation_stats'
output_table_principal_fn = os.path.join(table_path,'adcp_principal_validation.csv')
output_table_secondary_fn = os.path.join(table_path,'adcp_secondary_validation.csv')

# delete the table if told to do so
if delete_table_first:
       if os.path.exists(output_table_principal_fn):
              os.remove(output_table_principal_fn)
       if os.path.exists(output_table_secondary_fn):
              os.remove(output_table_secondary_fn)

# preload the model data
mdat = nc.MFDataset(mod_data_fn)

# pull out coordinates of model stations
xcoor = mdat.variables["station_x_coordinate"][:]
ycoor = mdat.variables["station_y_coordinate"][:]
if xcoor.ndim==2:
    # seems that some DFM versions add a time axis to these.
    # trust that time is the first dimension, and slice it off.
    xcoor=xcoor[0,:]
    ycoor=ycoor[0,:]
# convert utm coordinates to lat lon 
mll = utm_to_ll(np.c_[xcoor,ycoor]).T

##

# one-off prep work for ADCP plots - this stuff is slow, so do it outside
# the loop
mtime = mdat.variables["time"][:]
mu = mdat.variables["x_velocity"][:].data
mv = mdat.variables["y_velocity"][:].data
mdep = mdat.variables["zcoordinate_c"][:].data
mbedlevel = mdat.variables['bedlevel'][:].data
nt, nst, nel = mdep.shape
melev = -np.tile(mbedlevel, (nt,nel,1)).transpose([0,2,1]) + mdep  # elevation w.r.t. the bed
# convert model time (as seconds from 2012-08-01) to datetime64
tim_mod = np.datetime64('2012-08-01') + mtime.astype('timedelta64[s]')

# loop through ADCPs
for adcp_file in adcp_files:

    obs_data_fn = os.path.join('observations','noaa_adcp',adcp_file)

    print("Processing %s"%adcp_file)
    dat = nc.Dataset(obs_data_fn)

    dist = np.sqrt((mll[0,:]-dat.variables["longitude"][:].data)**2 +  (mll[1,:]-dat.variables["latitude"][:].data)**2)
    llind = np.argmin(dist) 
    print('found model station %f meters from %s observation station' % (dist[llind],adcp_file))
    # define observation variables
    time = dat.variables["time"][:].data
    u = dat.variables["u"][:].data.transpose()
    v = dat.variables["v"][:].data.transpose()
    ubar = dat.variables["u_davg"][:].data
    vbar = dat.variables["v_davg"][:].data
    dep = -dat.variables["depth"][:].data
    bedlevel = -dat.variables['station_depth'][:].data
    elev = dep - bedlevel # elevation w.r.t. the bed
    # convert observed time in seconds since 1970-01-01 to datetime64
    tim_obs = np.datetime64('1970-01-01') + time.astype('timedelta64[s]')

    # interpolate the model velocities onto the observed bin elevations
    mu_i1 = np.zeros((len(tim_mod), len(elev)))
    mv_i1 = np.zeros((len(tim_mod), len(elev)))
    for it in range(len(tim_mod)):
        mu_i1[it,:] = np.interp(elev, melev[it,llind,:], mu[it,llind,:])
        mv_i1[it,:] = np.interp(elev, melev[it,llind,:], mv[it,llind,:])
    mubar = np.mean(mu_i1,axis=1)
    mvbar = np.mean(mv_i1,axis=1)

    # check for overlapping observations and model data -- require 2 days of model spin-up
    tim_mod0 = np.datetime64('2012-08-01') + np.timedelta64(2,'D')
    if tim_obs[0] < tim_mod0:
        tmin = tim_mod0
    else:
        tmin = tim_obs[0]
    if tim_obs[-1] < tim_mod[-1]:
        tmax = tim_obs[-1]
    else:
        tmax = tim_mod[-1]

    if  tmin >= tmax:
        print("   Not enough data -- skipping")
        continue

    # figure out start times and end times
    start_time = str(tmin)
    stop_time = str(tmax)
    start_time_zoom = start_time
    stop_time_zoom = str(tmin + np.timedelta64(8,'D'))

    # rotating model and obs to principle axisa
    try:
        # Get NOAA reported flood direction
        flood_dir=float(dat['flood_dir'][:])
        # convert to "math" convention, and radians
        flood_dir=(90-flood_dir)*np.pi/180.
    except Exception:
        print("Failed to get flood dir?!")
        flood_dir=0.0 # east

    # get the observed and modeled data onto the same time axis
    tim_ref = np.datetime64('2012-08-01')
    dt_ref = np.timedelta64(1,'s')


    nt = len(tim_obs)
    nel = len(elev)
    mu_i = np.zeros((nt,nel))
    mv_i = np.zeros((nt,nel))
    for iel in range(nel):
        mu_i[:,iel] = np.interp((tim_obs-tim_ref)/dt_ref,
                        (tim_mod-tim_ref)/dt_ref, mu_i1[:,iel])
        mv_i[:,iel] = np.interp((tim_obs-tim_ref)/dt_ref,
                        (tim_mod-tim_ref)/dt_ref, mv_i1[:,iel])
    mubar_i = np.mean(mu_i,axis=1)
    mvbar_i = np.mean(mv_i,axis=1)
    overlap_i = np.logical_and(
                np.logical_and(~np.isnan(mubar_i), ~np.isnan(ubar)),
                np.logical_and(~np.isnan(mvbar_i), ~np.isnan(vbar)))
    mvec=np.asarray([mubar_i, mvbar_i]).T
    mtheta=principal_theta(mvec[overlap_i],positive=flood_dir)
    muvbar = rot(-mtheta,mvec).T
    
    # now rotate observed
    vec=np.asarray([ubar, vbar]).T
    # specifying positive=mtheta is supposed to help resolve
    # 180 degree ambiguity
    theta=principal_theta(vec[overlap_i],positive=mtheta)
    uvbar = rot(-theta,vec).T
    val_u_obs = uvbar[0,:]
    val_v_obs = uvbar[1,:]

    # go back and rotate all of model data
    rot_muvbar=rot(-mtheta,np.array([mubar,
                                     mvbar]).T )
    val_u_mod = rot_muvbar[:,0]
    val_v_mod = rot_muvbar[:,1]

    # min/max values
    ind_mod = np.logical_and(tim_mod>=tim_obs[0], tim_mod<=tim_obs[-1])
    max_val_u = np.max([np.max(val_u_obs), np.max(val_u_mod[ind_mod])])
    min_val_u = np.min([np.min(val_u_obs), np.min(val_u_mod[ind_mod])])
    max_val_v = np.max([np.max(val_v_obs), np.max(val_v_mod[ind_mod])])
    min_val_v = np.min([np.min(val_v_obs), np.min(val_v_mod[ind_mod])])
    
    max_val_u = 1.1*np.max([max_val_u, -min_val_u])
    min_val_u = -max_val_u
    max_val_v = 1.1*np.max([max_val_v, -min_val_v])
    min_val_v = -max_val_v
    
    sta_label = adcp_file[0:7] + ' (' + dat.station_name + ')'
    var_label_u = 'Principal Veloc. (m/s)'
    var_label_v = 'Secondary Veloc. (m/s)'

    output_fig_principal_fn = os.path.join('validation_plots','velocity','%s_velocity_principal.png' % adcp_file[0:7])
    output_fig_secondary_fn = os.path.join('validation_plots','velocity','%s_velocity_secondary.png' % adcp_file[0:7])
       
    validate_timeseries.validate_timeseries(tim_mod, val_u_mod, tim_obs, val_u_obs,
       start_time, stop_time, start_time_zoom, stop_time_zoom, min_val_u, max_val_u,
       var_label_u, sta_label, run_label, 
       output_fig_fn=output_fig_principal_fn, output_table_fn=output_table_principal_fn, 
       figsize=(10,3.5), dpi=100, 
       remove_bias=False, include_tidal=False, theta_obs=theta, theta_mod=mtheta, autofmtdate=True)
       
    validate_timeseries.validate_timeseries(tim_mod, val_v_mod, tim_obs, val_v_obs,
       start_time, stop_time, start_time_zoom, stop_time_zoom, min_val_v, max_val_v,
       var_label_v, sta_label, run_label, 
       output_fig_fn=output_fig_secondary_fn, output_table_fn=output_table_secondary_fn, 
       figsize=(10,3.5), dpi=100, 
       remove_bias=False, include_tidal=False, theta_obs=theta, theta_mod=mtheta, autofmtdate=True)