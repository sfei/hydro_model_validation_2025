import xarray as xr
import numpy as np
import netCDF4 as nc
import matplotlib.pyplot as plt
import cmocean.cm as cmo
import datetime as dt
import pandas as pd
import os,sys

from stompy import utils
from stompy.plot import plot_utils
import stompy.plot.cmap as scmap
from stompy.io.local import usgs_sfbay
from stompy.spatial import proj_utils
import stompy.model.delft.io as dio

# delete stats table at beginning of scritp?
delete_table_first = True

# coordinate conversions
ll_to_utm = proj_utils.mapper('WGS84','EPSG:26910')
utm_to_ll = proj_utils.mapper('EPSG:26910','WGS84')

# list of model runs
run_label_list = ['wy2013-v24', 'wy2014-v24', 'wy2015-v24', 'wy2016-v24', 'wy2017-v24', 'wy2018-v24', 'wy2019-v24', 'wy2020-v24', 'wy2021-v24', 'wy2022-v24', 'wy2023-v24']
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

# list of start and end times and zoom periods
start_time_list = ['%d-10-01' % yr for yr in [2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]]
stop_time_list =  ['%d-10-01' % yr for yr in [2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023]]

# stats table path
table_path = 'validation_stats'

# path to observational dataset and table with station coordinates
obs_data_fn = os.path.join('observations','peterson_cruise','wqdata.csv')
obs_coor_fn = os.path.join('observations','peterson_cruise','usgs_transect_station_coords.csv')

# stations in order of distance from station 36
st_orderd = [ 36. ,  35. ,  34. ,  33. ,  32. ,  31. ,  30. ,  29.5,  29. ,
        28. ,  27. ,  26. ,  25. ,  24. ,  23. ,  22. ,  21. ,  20. ,
        18. ,  17. ,  16. ,  15. ,  14. ,  13. ,  12. ,  11. ,  10. ,
         9. ,   8. ,   7. ,   6. ,   5. ,   4. ,   3. ,   2. , 649. ]#,
#       653. , 657. ]

# delete stations from peterson data cuz we don't have them in our model
del_sta = [653., 657.]

# station names to label
st_names = ["Calaveras Point", "Mowry Slough", "Newark Slough", "Dumbarton Bridge", "Ravenswood Point", 
            "Coyote Hills", "Redwood Creek", "Steinberger Slough", "S. San Mateo Bridge", "N. San Mateo Bridge",
            "SF Airport", "San Bruno Shoal", "Oyster Point", "Candlestick Point", "Hunter's Point", "Potrero Point",
            "Bay Bridge", "Blossom Rock", "Point Blunt", "Racoon Strait", "Charlie Buoy", "Point San Pablo",
            "Echo Buoy", "N. Pinole Point", "Pinole Shoal", "Mare Island", "Corckett", "Benicia", "Martinez",
            "Avon Pier", "Roe Island", "Middle Ground", "Simmons Point", "Pittsburg", "Chain Island", 
            "Sacramento River"] #,"Mid-Decker Island","Rio Vista"]

# max and min values for plotting
minsalt = 0
maxsalt = 38
difsalt = 2
mintemp = 4
maxtemp = 28
diftemp = 2

# load in USGS cruise data
df_obs_all=pd.read_csv(obs_data_fn)

# delete stations
for dst in del_sta:
    ind = df_obs_all['Station']==dst
    df_obs_all = df_obs_all.loc[~ind]

# dictionary to map transect stations to lat/lon
df_coords = pd.read_csv(obs_coor_fn,sep='\t')
st2lat = {}
st2lon = {}
for ist in range(len(df_coords)):    
    st2lat[df_coords.iloc[ist]['Station']] = df_coords.iloc[ist]['Latitude (degrees)']
    st2lon[df_coords.iloc[ist]['Station']] = df_coords.iloc[ist]['Longitude (degrees)']

# loop through salt and temp
for var_mod in ['salinity','temperature']:

    # initialize  
    isfirst = True

    # path to plots and tables
    plot_path = os.path.join('validation_plots', var_mod + '_transects')

    # variable label, min and max value, etc
    output_table_mean_fn = os.path.join(table_path,'%s_transects_mean.csv' % var_mod)
    output_table_diff_fn = os.path.join(table_path,'%s_transects_diff.csv' % var_mod)

    # delete the table if told to do so
    if delete_table_first:
        if os.path.exists(output_table_mean_fn):
            os.remove(output_table_mean_fn)
        if os.path.exists(output_table_diff_fn):
            os.remove(output_table_diff_fn)
    first_table_entry = True

    # loop through the runs
    for irun, run_label in enumerate(run_label_list):

        # print
        print('Variable: %s, Run %s' % (var_mod, run_label))

        # get start and stop time for this run
        start_time = start_time_list[irun]
        stop_time = stop_time_list[irun]

        # convert to numpy time
        t_start  = np.datetime64(start_time) 
        t_stop    = np.datetime64(stop_time)

        # take subset of observational data in time window of interest
        wq_time = df_obs_all['Date'].astype('datetime64[ns]')
        ind = np.logical_and ( wq_time>= t_start, wq_time<=t_stop)
        df = df_obs_all.loc[ind]
        
        # extract some variables from the cruise dataset wqdata.csv
        date1 = df['Date'].values.astype('datetime64[ns]')
        depth1 = df['Depth (m)'].values 
        salt1 = df['Salinity'].values
        temp1 = df['Temperature (Degrees Celsius)'].values
        dist1 = df['Distance from Sta. 36 (km)'].values
        station1 = df['Station'].values
        timestamps = []
        for i in range(len(df)):
            datestr = df.iloc[i]['Date']
            timestr = df.iloc[i]['Time']
            if len(timestr) < 5:
                timestr = '0' + timestr
            timestamps.append(pd.Timestamp(datestr + ' ' + timestr, tz='US/Pacific'))
        time1 = pd.DatetimeIndex(np.array(timestamps)).tz_convert('UTC')
        
        # put the cruise data in the same format as the old dataset from erddap
        # so rusty's and emma's script will work as is
        depth_axis = np.unique(depth1)
        date_axis = np.unique(date1)
        dist_axis = np.unique(dist1)
        ndepth = len(depth_axis)
        ndate = len(date_axis)
        ndist = len(dist_axis)
        station_axis = np.zeros(ndist)
        for ist in range(ndist):
            ind = dist1 == dist_axis[ist]
            station_axis[ist] = station1[ind][0]
        lat = np.vectorize(st2lat.get)(station_axis)
        lon = np.vectorize(st2lon.get)(station_axis)
        
        time = np.empty((ndate, ndist, ndepth), dtype='datetime64[ns]')
        time.fill('NaT')
        dist = dist_axis
        depth = np.nan*np.ones((ndate, ndist, ndepth), dtype=float)
        salt = np.nan*np.ones((ndate, ndist, ndepth), dtype=float)
        temp = np.nan*np.ones((ndate, ndist, ndepth), dtype=float)
        for idate in range(ndate):
            for idist in range(ndist):
                ind = np.logical_and(date1==date_axis[idate], dist1==dist_axis[idist])
                n = sum(ind)
                time[idate,idist,0:n] = time1[ind]
                depth[idate,idist,0:n] = depth1[ind]
                salt[idate,idist,0:n] = salt1[ind]
                temp[idate,idist,0:n] = temp1[ind]
        
        ## These times already come in as UTC. the date math below does everything in
        ## PST, so take the 8 hours back in 
        times = -8*3600 + (time - np.datetime64('1970-01-01T00:00:00')) / np.timedelta64(1, 's')
        
        ### fix nans in time record and fill in with valid times
        tvalid = utils.fill_invalid(times, axis=-1)
        tvalid = utils.fill_invalid(tvalid, axis=1)
        tvalid = utils.fill_invalid(tvalid, axis=0)
        times = tvalid

        ### Load in model his files, define variables, adjust times to same reference time as USGS data
        hisfile = mod_data_fn_list[irun]
        his = nc.MFDataset(hisfile)
        xcoor = his.variables["station_x_coordinate"][:]
        ycoor = his.variables["station_y_coordinate"][:]
        
        # load station names in xarray
        his_xr = xr.open_dataset(mod_data_fn_list[irun])
        mstation = his_xr['station_id'].values
        mstation = np.array([msta.decode('utf8') for msta in mstation])

        # get reference time from the mdu:
        t_ref_str = his['time'].units.strip('seconds since ')
        t_ref = pd.Timestamp(t_ref_str)
        dref=utils.to_unix(t_ref) # dt.datetime.strptime(emdu['time','refdate']

        dtz = -8*60*60 #+ time_shift/np.timedelta64(1,'s') # adjust UTC to PST
        if 'seconds' in his['time'].units:
            mtimes = his.variables["time"][:]+dref+dtz
        elif 'hours' in his['time'].units:
            mtimes = his.variables["time"][:]*3600+dref+dtz
        else:
            raise Exception('his file time units not hours or seconds, check units and add another option')

        msalt = his.variables["salinity"][:]
        mtemp = his.variables["temperature"][:]
        mdepth = his.variables["zcoordinate_c"][:]

        # number of z layers
        nlay = len(mdepth[0,0,:])

        if xcoor.ndim==2:
            # some DFM runs add time to coordinates
            xcoor=xcoor[0,:]
            ycoor=ycoor[0,:]
            
        mll = utm_to_ll(np.c_[xcoor, ycoor]).T

        # originally picked station based on x,y coordinates, switch to picking based on name
        llind = np.zeros(len(lat),np.int32)
        for i in range(len(llind)):
            #dist_ = np.sqrt((mll[0,:]-lon[i])**2 +  (mll[1,:]-lat[i])**2)
            #llind[i] = np.argmin(dist_) # np.where(dist_ == np.min(dist_))[0]
            if (int(station_axis[i])-station_axis[i])<0.1:
                sstr = '%-256s' % ('P' + str(int(station_axis[i]))) 
            else:
                sstr = '%-256s' % ('P' + str(station_axis[i]))
            if sstr in mstation:
                llind[i] = np.argmax(sstr==mstation)
            else:
                raise Exception('Station could not be found in model history file, consider adding to del_sta: %s' % sstr)

        tind = np.zeros(times[:,:,0].shape,np.int32)
        for i in range(tind.shape[0]): # loop over cruises
            for j in range(tind.shape[1]): # loop over stations within cruise
                ind=utils.nearest(mtimes, times[i,j,0]) # match on time at top of cast
                # if the match is more than a day off, assume the model
                # doesn't cover this cruise.
                if np.abs(mtimes[ind]-times[i,j,0])>86400:
                    ind=-1
                tind[i,j]=ind

        mdates = np.zeros((len(tind[:,0]), len(tind[0,:]), len(mdepth[0,0,:])))
        msalt_ = np.zeros((len(tind[:,0]), len(tind[0,:]), len(mdepth[0,0,:])))
        mtemp_ = np.zeros((len(tind[:,0]), len(tind[0,:]), len(mdepth[0,0,:])))
        mdepth_ = np.zeros((len(tind[:,0]), len(tind[0,:]), len(mdepth[0,0,:])))

        for i in range(len(msalt_[:,0,0])):
            for j in range(len(msalt_[0,:,0])):
                if tind[i,j]>=0:
                    msalt_[i,j,:] = msalt[tind[i,j], llind[j], :]
                    mdepth_[i,j,:] = mdepth[tind[i,j], llind[j], :]
                    mdates[i,j,:] = mtimes[tind[i,j]]
                    mtemp_[i,j,:] = mtemp[tind[i,j], llind[j], :]
                else:
                    msalt_[i,j,:] = np.nan
                    mdepth_[i,j,:] = np.nan
                    mdates[i,j,:] = np.nan
                    mtemp_[i,j,:] = np.nan

        msalt_ = np.ma.masked_where(msalt_ == -999., msalt_)
        mtemp_ = np.ma.masked_where(mtemp_ == -999., mtemp_)
        mdepth_ = np.ma.masked_where(mdepth_ == -999., mdepth_)

        mdist_ = np.zeros((len(dist), len(mdepth_[0,0,:])))
        for i in range(len(mdepth_[0,0,:])):
            mdist_[:,i] = dist[:]

        coords={'date': (['date'], np.arange(len(tind))),
                'Distance_from_station_36': (['Distance_from_station_36'], dist), 
                'prof_sample': (['prof_sample'], np.arange(nlay)),
                'depth': (['date', 'Distance_from_station_36', 'prof_sample'], mdepth_),
                'times': (['date', 'Distance_from_station_36', 'prof_sample'], mdates)}
        mdat = xr.Dataset({'salinity': (['date', 'Distance_from_station_36', 'prof_sample'], msalt_)},
                              coords=coords)
        mdat['temperature'] = ('date', 'Distance_from_station_36', 'prof_sample'), mtemp_
                
        if 1: # Take out the freesurface droop, which is a kind of distracting
            # Freesurface droop is at least from the tidal variations in freesurface
            # over the cruise, and probably also includes some sigma-coordinate confusion.
            # It's slightly wrong to zero this out without worrying about the sigma-coordinate
            # stuff, but overall it's a fairly qualitative figure anyway
            deltadepth = mdat.depth.values[:][:,:,9] - mdat.depth.values[:][:,:,8]
            surfaceelev = mdat.depth.max(dim='prof_sample') + 0.5*deltadepth
            #mdat.depth.values[:] = mdat.depth - mdat.depth.max(dim='prof_sample')
            mdat.depth.values[:] = mdat.depth - surfaceelev
            
        # occasionally there is a just a single profile sample in a cast
        # this disrupts the contour plots.  Set this to 2 or more to
        # drop those profiles
        min_samples_per_profile=2

        salt_cmap=cmo.matter_r
        temp_cmap=cmo.thermal

        # avg times for plotting and figure names
        t = np.nanmean(np.nanmean(times,axis=-1),axis=-1)

        for d in range(len(tind[:,0])):

            print('date %d of %d' % (d, len(tind[:,0])))
            # counter-intuitive - but because above we already took 8 hours off
            # to put t[:] into PST, here we tell python it's UTC, so that python
            # doesn't try to further correct for timezones.  utcfromtimestamp doesn't
            # set a time zone on the return value, and doesn't try to make any
            # time zone adjustments
            cruise_start=dt.datetime.utcfromtimestamp(t[d])
            cruise_label=cruise_start.strftime('%Y-%m-%d')    

            if np.all(tind[d,:]<0):
                print("Cruise %s is not covered by model run"%cruise_label)
                continue
        
            if var_mod == 'salinity':
                field_label = 'Salinity [ppt]'
                strat_label = 'Max - Min [ppt]' 
                minval = minsalt
                maxval = maxsalt
                difval = difsalt
                cmap = salt_cmap
            else:
                field_label = 'Temperature [$^o$C]'
                strat_label = 'Max - Min [$^o$C]' 
                minval = mintemp
                maxval = maxtemp
                difval = diftemp
                cmap = temp_cmap
            val_contours=np.arange(minval,maxval+difval,difval)

            # choose a single cruise
            icruise=date_axis==date_axis[d] 
            if var_mod=='salinity':
                cruise_field = salt[icruise,:,:][0,:,:]
            else:
                cruise_field = temp[icruise,:,:][0,:,:]
            cruise_depth = -depth[icruise,:,:][0,:,:]
        
            bad_profiles = np.isfinite(cruise_field).sum(axis=1) < min_samples_per_profile
            cleaned=cruise_field.copy()
            # Just set the whole column to nan, and it will get dropped from the contour plots.
            cleaned[bad_profiles,:] = np.nan

            if np.any(~np.isnan(cleaned)):

                fig,ax=plt.subplots(nrows=4, figsize=(8.5,11), height_ratios=[1,1,0.66,0.66],sharex=True)
                fig.subplots_adjust(bottom=0.14)
            
                ax[0].axis('tight')

                cleaned_da = xr.DataArray(data=cleaned,
                                          dims=['Distance_from_station_36', 'prof_sample'],
                                          coords=dict(
                                                 prof_sample=(['prof_sample'], np.arange(0,cruise_depth.shape[1])),
                                                 Distance_from_station_36=(['Distance_from_station_36'], dist),
                                                 depth=(['Distance_from_station_36', 'prof_sample'], cruise_depth)))
            
                obs=plot_utils.transect_tricontourf(cleaned_da,ax=ax[0],V=val_contours,
                                                    cmap=cmap,
                                                    xcoord='Distance_from_station_36',
                                                    ycoord='depth',
                                                    extend='max', rasterized=True)
                obsl=plot_utils.transect_tricontour(cleaned_da,ax=ax[0],V=val_contours,
                                                    colors='k',linewidths=0.8,alpha=0.5,
                                                    xcoord='Distance_from_station_36',
                                                    ycoord='depth', rasterized=True)
                
                ax[0].set_ylabel('Depth (m)')
            
                ax0_pos=ax[0].get_position()
                cbar0 = plt.colorbar(obs,label=field_label,
                                     cax=plt.gcf().add_axes((0.93,ax0_pos.ymin,0.01,ax0_pos.height)))
                ax[0].set_title('Cruise %s' % cruise_label)

                
                ax[0].text(0.975, 0.05, '(a)', transform=ax[0].transAxes, va='bottom', ha='right')

                ax[1].axis('tight')
                mod=plot_utils.transect_tricontourf(mdat.isel(date=d)[var_mod],ax=ax[1],V=val_contours,
                                                    cmap=cmap,
                                                    xcoord='Distance_from_station_36',
                                                    ycoord='depth',
                                                    extend='max', rasterized=True)
                modl=plot_utils.transect_tricontour(mdat.isel(date=d)[var_mod],ax=ax[1],V=val_contours,
                                                    colors='k',linewidths=0.8,alpha=0.5,
                                                    xcoord='Distance_from_station_36',
                                                    ycoord='depth', rasterized=True)
                
                ax[1].set_ylabel('Depth (m)')
                ax1_pos=ax[1].get_position()
                cbar1 = plt.colorbar(mod,label=field_label, cax=plt.gcf().add_axes((0.93,ax1_pos.ymin,0.01,ax1_pos.height)))

                ax[1].text(0.975, 0.05, '(b)', transform=ax[1].transAxes, va='bottom', ha='right')

                # modeled and observed distance
                mdist = mdat.isel(date=d)["Distance_from_station_36"].values
                odist = dist
                
                # compute modeled and observed depth average
                mdat_cruise=mdat.isel(date=d)
                mmean = np.nanmean(mdat_cruise[var_mod].values, axis=-1)
                omean = np.nanmean(cruise_field, axis=-1)

                # compute modeled and observed stratification
                mstrat=np.nanmax(mdat_cruise[var_mod],axis=-1) - np.nanmin(mdat_cruise[var_mod],axis=-1)
                ostrat=np.nanmax(cruise_field,axis=-1) - np.nanmin(cruise_field,axis=-1)

                # add mean and strat to plot
                ln2 = ax[2].plot(odist, omean, 'o-', label="Observed: Depth Avg", color="k", linewidth=1.5, markersize=4, rasterized=True)
                ln1 = ax[2].plot(mdist, mmean, 'o-', label="Modeled:  Depth Avg", color="m", linewidth=1.5, markersize=3, rasterized=True)
                ax[2].set_ylabel(field_label)
                maxy = np.nanmax([np.nanmax(omean),np.nanmax(mmean)])
                ax[2].set_ylim((0,1.05*maxy))
                ax[2].grid()
                ax[2].legend(loc='lower left')

                ax[2].text(0.975, 0.90, '(c)', transform=ax[2].transAxes, va='top', ha='right')

                #if 0: # get a "real" ds/dz
                #    mdz=np.nanmax(mdat_cruise['depth'],axis=-1) - np.nanmin(mdat_cruise['depth'],axis=-1)
                #    mstrat=mstrat/mdz
                #    
                #    odz=np.nanmax(cruise_depth,axis=-1) - np.nanmin(cruise_depth,axis=-1)
                #    ostrat=ostrat/odz
                ln4 = ax[3].plot(odist,
                               ostrat,
                               'o-', label="Observed: Max - Min", color="k", alpha=1., markersize=4, rasterized=True)                
                ln3 = ax[3].plot(mdist,
                               mstrat,
                               'o-', label="Modeled:  Max - Min", color="m", alpha=1., markersize=3, rasterized=True)
                #ax2.tick_params('y', colors="slateblue")
                #ax2.set_ylabel(strat_label, color="slateblue")
                ax[3].set_ylabel(field_label)
                maxy = np.nanmax([np.nanmax(ostrat),np.nanmax(mstrat)])
                ax[3].set_ylim((0,1.05*maxy))
                ax[3].grid()
                ax[3].legend(loc='upper left')

                ax[3].set_xticks(dist[::3])

                ax[3].text(0.975, 0.90, '(d)', transform=ax[3].transAxes, va='top', ha='right')
            
                ax[0].axis(xmin=-1,xmax=134)
            
                xxyy0=ax[0].axis()
                xxyy1=ax[1].axis()
                ax[0].axis(ymin=min(xxyy0[2],xxyy1[2]),
                           ymax=max(xxyy0[3],xxyy1[3]))
                ax[3].set_xticklabels(st_names[::3], rotation=45,ha='right')
            
                ax[0].text(0.02,0.05,"Observed",transform=ax[0].transAxes,fontsize=12)
                ax[1].text(0.02,0.05,"Model",transform=ax[1].transAxes,fontsize=12)
                
                maxdepth=np.min([np.min(ax[0].get_ylim()),np.min(ax[1].get_ylim())])
                ax[0].set_ylim((maxdepth,0))
                ax[1].set_ylim((maxdepth,0))

                fig.savefig(os.path.join(plot_path,("cruise_%s_" % var_mod) + cruise_start.strftime('%Y%m%d') + ".png"), dpi=150)

                plt.close('all')

                # now that we are done plotting, let's generate validation statistics,
                # first off interpolating model data onto the existing observed data
                mmean = np.interp(odist, mdist, mmean)
                mstrat = np.interp(odist, mdist, mstrat)

                # accumulate mean and strat 
                if isfirst:
                    time_list = [cruise_label]
                    dist_list = [odist]
                    omean_list = [omean]
                    ostrat_list = [ostrat]
                    mmean_list = [mmean]
                    mstrat_list = [mstrat]
                    isfirst = False
                else:
                    time_list.append(cruise_label)
                    dist_list.append(odist)
                    omean_list.append(omean)
                    ostrat_list.append(ostrat)
                    mmean_list.append(mmean)
                    mstrat_list.append(mstrat)

                columns=['Date','Run','Num. Stations',
                         'Mean Observed','St. Dev. Observed','Min Observed','Max Observed',
                         'Mean Modeled','St. Dev. Modeled', 'Min Modeled','Max Modeled',
                         'Bias','RMSE','ubRMSE','Skill','r^2']

                # if this is the first table entry, read the existing table or create 
                # a pandas dataframe
                if first_table_entry:

                    if os.path.exists(output_table_mean_fn):
                        df_mean = pd.read_csv(output_table_mean_fn)
                    else:
                        df_mean = pd.DataFrame(columns=columns)
                        
                    if os.path.exists(output_table_diff_fn):
                        df_diff = pd.read_csv(output_table_diff_fn)
                    else:
                        df_diff = pd.DataFrame(columns=columns)

                    first_table_entry = False

                # first write depth average
                valid = np.isfinite(mmean*omean)
                nstation = np.sum(valid)
                if np.any(valid):
                    mod_values = mmean[valid]
                    obs_values = omean[valid]
                    bias=np.mean(mod_values - obs_values)
                    ms=utils.model_skill(mod_values,obs_values)
                    r2=np.corrcoef(mod_values,obs_values)[0,1]
                    rmse=utils.rms(mod_values - obs_values)
                    ubrmse = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))
                    mean_obs = np.mean(obs_values)
                    max_obs = np.max(obs_values)
                    min_obs = np.min(obs_values)
                    ubrms_obs = np.sqrt(np.mean((obs_values - mean_obs)**2))
                    mean_mod = np.mean(mod_values)
                    max_mod = np.max(mod_values)
                    min_mod = np.min(mod_values)
                    ubrms_mod = np.sqrt(np.mean((mod_values - mean_mod)**2))

                    data = [cruise_label, run_label, nstation, 
                            mean_obs, ubrms_obs, min_obs, max_obs,
                            mean_mod, ubrms_mod, min_mod, max_mod,
                            bias, rmse, ubrmse, ms, r2]

                    df_mean.loc[len(df_mean)] = data

                # then write difference
                valid = np.isfinite(mstrat*ostrat)
                nstation = np.sum(valid)
                if np.any(valid):
                    mod_values = mstrat[valid]
                    obs_values = ostrat[valid]
                    bias=np.mean(mod_values - obs_values)
                    ms=utils.model_skill(mod_values,obs_values)
                    r2=np.corrcoef(mod_values,obs_values)[0,1]
                    rmse=utils.rms(mod_values - obs_values)
                    ubrmse = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))
                    mean_obs = np.mean(obs_values)
                    max_obs = np.max(obs_values)
                    min_obs = np.min(obs_values)
                    ubrms_obs = np.sqrt(np.mean((obs_values - mean_obs)**2))
                    mean_mod = np.mean(mod_values)
                    max_mod = np.max(mod_values)
                    min_mod = np.min(mod_values)
                    ubrms_mod = np.sqrt(np.mean((mod_values - mean_mod)**2))

                    data = [cruise_label, run_label, nstation, 
                            mean_obs, ubrms_obs, min_obs, max_obs, 
                            mean_mod, ubrms_mod, min_mod, max_mod, 
                            bias, rmse, ubrmse, ms, r2]

                    df_diff.loc[len(df_diff)] = data

    time = np.array(time_list).astype('datetime64[D]')
    dist = np.array(dist_list)
    omean = np.array(omean_list)
    ostrat = np.array(ostrat_list)
    mmean = np.array(mmean_list)
    mstrat = np.array(mstrat_list)

    # save depth average and stratification as npz file for plotting later
    outfile = os.path.join(table_path,'%s_profiles.npz' % var_mod)
    np.savez(outfile, time=time, dist=dist, 
             omean=omean, ostrat=ostrat, mmean=mmean, mstrat=mstrat, allow_pickle=True)
    
    df_mean.to_csv(output_table_mean_fn)
    df_diff.to_csv(output_table_diff_fn)