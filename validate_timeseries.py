
import sys, os
import numpy as np
import matplotlib.pyplot as plt
from stompy import filters
from stompy import utils
import xarray as xr
import pandas as pd
from matplotlib.gridspec import GridSpec

def extract_at_x_y_mab(data_mod, var_mod, x_obs, y_obs, mab_obs=None, mbs_obs=None, mbmllw_obs=None, max_dist=500):

    '''
    This function reads the history output from a Delft3D-FM run and 
    extracts data from the nearest observation station at the given 
    elevation provided as meters above bottom. Interpolation over depth
    is used to give a precise value at the designated meters above bottom

    Input variables:

        data_mod        = a Delft3D-FM history file loaded as an xarray dataset
        var_mod         = a string designating the variable to use within the 
                          history file, e.g., 'waterlevel', 'salinity', 
                          'temperature', 'x_velocity', 'y-velocity'
        x_obs           = UTM Zone 10N x-coordinate for observation station
        y_obs           = UTM Zone 10N y-coordinate for observation station
        mab_obs         = meters above bottom for the sensor
                          (if this is None, code uses meters below surface or meters
                          below MLLW)
        mbs_obs         = meters below surface for the sensor 
                          (typically set to None, but option to use instead of mbs_obs
                          or mbmllw_obs)
        mbmllw_obs      = meters below MLLW for the sensor 
                          (probably better to use than mab_obs when model bathymetry
                          does not corretly resolve sensor depth)
        max_dist        = maximum distance in meters allowed between (x_obs, y_obs) 
                          and location of nearest observation station in the model

    Output variables:

        tim_mod         = a numpy datetime64 array corresponding to the time 
                          stamps for the model data
        val_mod         = a numpy array with the model data extracted at the 
                          station nearest to (x_obs, y_obs) and at the designated
                          meters above bottom

    '''
    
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
    
    # extract the model data at the depth of the sensor given in meters above bottom
    if len(data_mod.bedlevel.shape)==2:
        bed_level = data_mod.bedlevel.values[0,ixy_mod]
    else:
        bed_level = data_mod.bedlevel.values[ixy_mod]
    depths = (data_mod.waterlevel.values - bed_level)[:,ixy_mod]
    nlayer = len(data_mod.laydim)  
    zlayer = (np.arange(nlayer) + 0.5)/nlayer
    print('WARNING: this code assumes even vertical layers')
    mab_mod = np.outer(depths, zlayer) # beters above bottom
    mbmllw_mod = -(mab_mod + bed_level)
    mbs_mod = np.fliplr(mab_mod)       # meters below surface is just the revers of meters above bottom if layers are even
    val_mod_lay = data_mod[var_mod][:,ixy_mod,:].values
    tim_mod = data_mod.time.values
    ntime = len(tim_mod)
    val_mod = np.zeros(ntime)
    if (not mab_obs is None) and (mbs_obs is None) and (mbmllw_obs is None):
        for itime in range(ntime):
            val_mod[itime] = np.interp(mab_obs, mab_mod[itime,:], val_mod_lay[itime,:])
    elif (not mbs_obs is None) and (mab_obs is None) and (mbmllw_obs is None):
        for itime in range(ntime):
            val_mod[itime] = np.interp(mbs_obs, mbs_mod[itime,:], val_mod_lay[itime,:])
    elif (not mbmllw_obs is None) and (mbs_obs is None) and (mab_obs is None):
        for itime in range(ntime):
            val_mod[itime] = np.interp(mbmllw_obs, mbmllw_mod[itime,:], val_mod_lay[itime,:])
    else:
        raise Exception('Either mab_obs or mbs_obs must be None, and the other must have a value in meters')

    return tim_mod, val_mod

def validate_timeseries(tim_mod, val_mod, tim_obs, val_obs,
       start_time, stop_time, start_time_zoom, stop_time_zoom, min_val, max_val,
       var_label, sta_label, run_label, 
       output_fig_fn, output_table_fn, figsize=(11,7), dpi=200, 
       remove_bias=False, include_tidal=True, theta_obs=None, theta_mod=None, autofmtdate=False):

    ''' 
    This function creates a validation figure and tabulates 
    validation statistics to compare modeled to observed timeseries
    in the style of UnTrim papers e.g. Gross et al. (2009) 

    The model data is provided in the form of Delft3D-FM history 
    output, i.e., a netcdf file. The observational times and values
    must be provided as numpy arrays, with the times in numpy 
    datetime64 format.

    Here's a description of the various inputs:

        tim_mod         = a numpy datetime64 array corresponding to the time 
                          stamps for the model data
        val_mod         = a numpy array with the model data
        tim_obs         = a numpy datetime64 array corresponding to the time 
                          stamps for the observational data, should be in the
                          same time zone as tim_mod
        val_obs         = a numpy array with the observational data
        start_time      = start time for model/observation 
                          comparision in string format, e.g., '2017-10-01'
        stop_time       = stop time for model/observation 
                          comparision in string format, e.g., '2018-10-01'
        start_time_zoom = start time for zoomed in plot of raw 
                          data in string format, e.g., '2017-10-01'
        stop_time_zoom  = stop time for zoomed in plot of raw 
                          data in string format, e.g., '2017-11-01'
        min_val         = minimum value for plot axes
        max_val         = maximum value for plot axes
        var_label       = variable label for plots and tables, 
                          e.g., 'Temp. ($^o$C)'
        sta_label       = variable label for plots and tables, 
                          e.g., 'USGS Dumbarton Bridge (373015122071000)'
        run_label       = run label, e.g., 'wy2018-v24'
        output_fig_fn   = path to output figure, e.g., 'outfigure.png'
        output_table_fn = path to output table, e.g., 'outtable.csv'
        figsize         = figure size, default is (11,7)
        dpi             = resolution for saved figure, default is 300
        remove_bias     = subtract the means of the timeseries before comparing?
                          default is False, set to True when comparing water level
        include_tidal   = flag to include tidally filtered data in the 
                          validation plots
        theta_obs       = angle of observed adcp velocity vector, None by default
        theta_mod       = angle of modeled adcp velocity vector, None by default
        autofmtdate     = auto format date/time axis on plot?
        heatmap         = use heatmap instead of scatter plot model vs. obs

    '''
    
    # now we have the model and observed data, select all data within one month of start and stop
    ind = np.logical_and(tim_obs>=(np.datetime64(start_time)-np.timedelta64(30,'D')),
                         tim_obs<=(np.datetime64(stop_time)+np.timedelta64(30,'D')))
    tim_obs = tim_obs[ind]
    val_obs = val_obs[ind]
    ind = np.logical_and(tim_mod>=(np.datetime64(start_time)-np.timedelta64(30,'D')),
                         tim_mod<=(np.datetime64(stop_time)+np.timedelta64(30,'D')))
    tim_mod = tim_mod[ind]
    val_mod = val_mod[ind] 
    
    # insert nan values into observational data where gaps are greater than 4 time steps
    dt_obs = np.median(np.diff(tim_obs))
    igaps = np.argwhere(np.diff(tim_obs) > 4*dt_obs)[:,0] + 1
    tim_obs = np.insert(tim_obs, igaps, tim_obs[igaps]+dt_obs)
    val_obs = np.insert(val_obs, igaps, np.nan)

    # code assumes that the observational data time axis is finer scale than
    # the model time axis
    dt_mod = tim_mod[1] - tim_mod[0]
    assert dt_mod >= dt_obs

    # interpolate both observed and modeled data onto the finest scale time axis
    dt_i = np.min([dt_mod,dt_obs])
    tim_i = np.arange(tim_mod[0], tim_mod[-1]+dt_i, dt_i)
    val_obs_i = np.interp((tim_i-np.datetime64(start_time))/np.timedelta64(1,'s'), 
                          (tim_obs-np.datetime64(start_time))/np.timedelta64(1,'s'), val_obs,
                          left=np.nan, right=np.nan)
    val_mod_i = np.interp((tim_i-np.datetime64(start_time))/np.timedelta64(1,'s'), 
                          (tim_mod-np.datetime64(start_time))/np.timedelta64(1,'s'), val_mod,
                          left=np.nan, right=np.nan)

    # now find the lag based on the interpolated data
    dt_min = dt_i/np.timedelta64(1,'m')
    max_lag_min = np.timedelta64(7,'h')/np.timedelta64(1,'m')
    max_lag_n = int(max_lag_min/dt_min)
    maxcorr = 0
    for n in range(-max_lag_n, max_lag_n+1):
        if n==0:
            val_mod_shifted = val_mod_i
            val_obs_shifted = val_obs_i
        elif n>0:
            val_mod_shifted = val_mod_i[n:]
            val_obs_shifted = val_obs_i[:-n]
        elif n<0:
            val_obs_shifted = val_obs_i[(-n):]
            val_mod_shifted = val_mod_i[:n]
        igood = np.logical_and(~np.isnan(val_mod_shifted), ~np.isnan(val_obs_shifted))
        corr = np.corrcoef(val_mod_shifted[igood], val_obs_shifted[igood])[0,1]
        if corr>maxcorr:
            maxcorr=corr
            nlag = n
    lag_min = nlag * dt_min

    # shift the obsered data in time to eliminate the lag
    tim_obs = tim_obs + nlag*dt_i
    
    # interpolate observed data onto model time axis for stats
    val_obs = np.interp((tim_mod-np.datetime64(start_time))/np.timedelta64(1,'s'), 
                        (tim_obs-np.datetime64(start_time))/np.timedelta64(1,'s'), val_obs,
                        left=np.nan, right=np.nan)
    
    # run a lowpass filter
    lp_win_hrs = 40
    dt_hrs = np.median(np.diff(tim_mod))/np.timedelta64(1,'h')
    lp_win = int(lp_win_hrs / dt_hrs)
    val_mod_f = filters.lowpass_fir(val_mod,lp_win)
    val_obs_f = filters.lowpass_fir(val_obs,lp_win)
    
    # now that we have filtered the data, select just the data inside the target
    # time window, for both filtered and raw
    ind = np.logical_and(tim_mod>=np.datetime64(start_time),
                         tim_mod<=np.datetime64(stop_time))
    tim_mod = tim_mod[ind]
    val_mod = val_mod[ind]
    val_obs = val_obs[ind]
    val_mod_f = val_mod_f[ind]
    val_obs_f = val_obs_f[ind]

    # if remove_bias flag is set, then subtract the mean of both model and observed
    # data during the times when we have both
    if remove_bias:
        igood = np.logical_and(~np.isnan(val_mod), ~np.isnan(val_obs))
        val_mod = val_mod - np.mean(val_mod[igood])
        val_obs = val_obs - np.mean(val_obs[igood])

        igood = np.logical_and(~np.isnan(val_mod_f), ~np.isnan(val_obs_f))
        val_mod_f = val_mod_f - np.mean(val_mod_f[igood])
        val_obs_f = val_obs_f - np.mean(val_obs_f[igood])

        igood = np.logical_and(~np.isnan(val_mod_i), ~np.isnan(val_obs_i))
        val_mod_i = val_mod_i - np.mean(val_mod_i[igood])
        val_obs_i = val_obs_i - np.mean(val_obs_i[igood])
    
    # stats for filtered data
    igood = np.logical_and(~np.isnan(val_mod_f), ~np.isnan(val_obs_f))
    bias_f = np.mean(val_mod_f[igood] - val_obs_f[igood])
    rmse_f = np.sqrt(np.mean((val_mod_f[igood] - val_obs_f[igood])**2))
    ubrmse_f = np.sqrt(np.mean(((val_mod_f[igood]-np.mean(val_mod_f[igood])) - 
                                (val_obs_f[igood]-np.mean(val_obs_f[igood])))**2))
    skill_f=utils.model_skill(val_mod_f[igood],val_obs_f[igood])
    r2_f=np.corrcoef(val_mod_f[igood],val_obs_f[igood])[0,1]
    mean_obs_f = np.mean(val_obs_f[igood])
    min_obs_f = np.min(val_obs_f[igood])
    max_obs_f = np.max(val_obs_f[igood])
    ubrms_obs_f = np.sqrt(np.mean((val_obs_f[igood] - mean_obs_f)**2))
    mean_mod_f = np.mean(val_mod_f[igood])
    min_mod_f = np.min(val_mod_f[igood])
    max_mod_f = np.max(val_mod_f[igood])
    ubrms_mod_f = np.sqrt(np.mean((val_mod_f[igood] - mean_mod_f)**2))
    
    # stats for unfiltered shifted data
    igood = np.logical_and(~np.isnan(val_mod), ~np.isnan(val_obs))
    bias = np.mean(val_mod[igood] - val_obs[igood])
    rmse = np.sqrt(np.mean((val_mod[igood] - val_obs[igood])**2))
    ubrmse = np.sqrt(np.mean(((val_mod[igood]-np.mean(val_mod[igood])) - 
                                (val_obs[igood]-np.mean(val_obs[igood])))**2))
    skill=utils.model_skill(val_mod[igood],val_obs[igood])
    r2=np.corrcoef(val_mod[igood],val_obs[igood])[0,1]
    A, b = np.polyfit(val_obs[igood], val_mod[igood], 1)
    mean_obs = np.mean(val_obs[igood])
    min_obs = np.min(val_obs[igood])
    max_obs = np.max(val_obs[igood])
    ubrms_obs = np.sqrt(np.mean((val_obs[igood] - mean_obs)**2))
    mean_mod = np.mean(val_mod[igood])
    min_mod = np.min(val_mod[igood])
    max_mod = np.max(val_mod[igood])
    ubrms_mod = np.sqrt(np.mean((val_mod[igood] - mean_mod)**2))
    
    # add validation statistics to table
    columns=['Run','Variable','Station',
             'Mean Observed (Filtered)','St. Dev. Observed (Filtered)','Min Observed (Filtered)','Max Observed (Filtered)',
             'Mean Modeled (Filtered)','St. Dev. Modeled (Filtered)','Min Modeled (Filtered)','Max Modeled (Filtered)',
             'Bias (Filtered)','RMSE (Filtered)','ubRMSE (Filtered)','Skill (Filtered)','r2 (Filtered)',
             'Mean Observed','St. Dev. Observed','Min Observed','Max Observed',
             'Mean Modeled','St. Dev. Modeled','Min Modeled','Max Modeled',
             'Lag (min)','Amplitude','Intercept','Bias','RMSE','ubRMSE','Skill','r2']
    data = [run_label,var_label,sta_label,
             mean_obs_f,ubrms_obs_f,min_obs_f,max_obs_f,
             mean_mod_f,ubrms_mod_f,min_mod_f,max_mod_f,
             bias_f,rmse_f,ubrmse_f,skill_f,r2_f,
             mean_obs,ubrms_obs,min_obs,max_obs,
             mean_mod,ubrms_mod,min_mod,max_mod,
             lag_min,A,b,bias,rmse,ubrmse,skill,r2]
    if not theta_obs is None:
        columns.append('theta_obs')
        data.append(theta_obs)
    if not theta_mod is None:
        columns.append('theta_mod')
        data.append(theta_mod)
    if not os.path.exists(output_table_fn):
        df = pd.DataFrame(columns=columns)
        df.loc[0] = data
    else: 
        df = pd.read_csv(output_table_fn, index_col=0)
        df.loc[len(df)] = data
    df.to_csv(output_table_fn)
    
    # make the validation figure
    fig = plt.figure(figsize=figsize,constrained_layout=True)
    if include_tidal:
        gs = GridSpec(2, 3, figure=fig)
        ax2 = fig.add_subplot(gs[0, :])
        ax1 = fig.add_subplot(gs[1,0:2])
        ax3 = fig.add_subplot(gs[1,2])
        subplot_labels=['(b)','(a)','(c)']
    else:
        gs = GridSpec(1, 3, figure=fig)
        ax1 = fig.add_subplot(gs[0:2])
        ax3 = fig.add_subplot(gs[2])
        subplot_labels=['(a)','(b)']

    # first zoom in on the raw data
    ind = np.logical_and(tim_i>=np.datetime64(start_time_zoom),
                         tim_i<=np.datetime64(stop_time_zoom))
    ax1.plot(tim_i[ind], val_obs_i[ind], 'k', linewidth=2, label='Observed', rasterized=True)
    ax1.plot(tim_i[ind], val_mod_i[ind], 'm', linewidth=1.5, label='Modeled', rasterized=True)
    ax1.grid()
    ax1.set_ylim((min_val, max_val))
    ax1.set_xlim((np.datetime64(start_time_zoom), np.datetime64(stop_time_zoom)))
    ax1.set_ylabel(var_label)
    ax1.legend(loc='lower left')
    ax1.text(0.95, 0.05, subplot_labels[0], transform=ax1.transAxes, va='bottom', ha='right')
    
    # then plot the tidally filtered data
    if include_tidal:
        ax2.plot(tim_mod, val_obs_f, 'k', linewidth=2, label='Observed', rasterized=True)
        ax2.plot(tim_mod, val_mod_f, 'm', linewidth=1.5, label='Modeled', rasterized=True)
        ax2.grid()
        ax2.set_ylim((min_val, max_val))
        ax2.set_xlim((np.datetime64(start_time), np.datetime64(stop_time)))
        ax2.set_ylabel('Tidally-Averaged ' + var_label)
        ax2.legend(loc='lower left')
        ax2.text(0.95, 0.05, subplot_labels[1], transform=ax2.transAxes, va='bottom', ha='right')
    
    # finally plot the raw data as a scatter plot with
    # best fit line and validation stats
    if remove_bias:
        label1 = 'Y = %0.3fX' % A
        label2 = 'Lag = %0.1f min\nRMSE = %0.3f\nskill = %0.3f\nR$^2$ = %0.3f' % (lag_min,rmse,skill,r2)
    else:
        label1 = 'Y = %0.3fX\n+ %0.3f' % (A,b)
        label2 = 'Lag = %0.1f min\nbias = %0.3f\nubRMSE = %0.3f\nskill = %0.3f\nR$^2$ = %0.3f' % (
            lag_min,bias,ubrmse,skill,r2)
    xfit = np.array([min_val, max_val])
    yfit = A * xfit + b
    ax3.plot(val_obs, val_mod, '.', color='m', markersize=1, rasterized=True)
    ax3.plot(xfit, yfit, 'k', linewidth=2, label=label1, rasterized=True)
    ax3.grid()
    ax3.plot([],[],'.',alpha=0,label=label2, rasterized=True)
    ax3.set_xlim((min_val, max_val))
    ax3.set_ylim((min_val, max_val))
    if 'Veloc' in var_label:
        ax3.set_xlabel('Observed (m/s)')
        ax3.set_ylabel('Modeled (m/s)')
    elif 'Water Level' in var_label:
        ax3.set_xlabel('Observed (m)')
        ax3.set_ylabel('Modeled (m)')
    else:
        ax3.set_xlabel('Observed ' + var_label)
        ax3.set_ylabel('Modeled ' + var_label)
    #ax3.legend(loc='upper left')
    ax3.legend(loc='center left',bbox_to_anchor=(1,0.5))
    ax3.text(0.95, 0.05, subplot_labels[-1], transform=ax3.transAxes, va='bottom', ha='right')

    # if (not theta_obs is None) and (not theta_mod is None):

    #     mid_y=0.5*(np.sin(theta_mod)+np.sin(theta_obs))

    #     # add a pair of arrows to indicate the positive velocity direction
    #     length=0.17
    #     xy=(1-length,length)
    #     for a_theta,label,lw,col in [(theta_obs,'Obs',1.4,'k'),
    #                                  (theta_mod,'Mod',0.8,'m')]:
    #         xy_tip=(xy[0] + length*np.cos(a_theta),
    #                 xy[1] + length*np.sin(a_theta))
    #         # Draw the arrow:
    #         ax3.annotate("",
    #                 xy=xy_tip,
    #                 xycoords='axes fraction',
    #                 xytext=xy,
    #                 textcoords='axes fraction',
    #                 arrowprops=dict(arrowstyle="->",connectionstyle="arc3",color=col),
    #         )
    #         xy_label=(xy[0]+0.65*length*np.cos(a_theta),
    #                   xy[1]+0.65*length*np.sin(a_theta))
    #         if np.sin(a_theta) > mid_y:
    #             # And the label separately
    #             ax3.text( xy_label[0],xy_label[1],
    #                      "%s\n "%label,transform=ax3.transAxes,color=col,
    #                      va='center',ha='center',
    #                      rotation= (a_theta*180/np.pi +90)%180. - 90)
    #         else:
    #             # And the label separately
    #             ax3.text(  xy_label[0],xy_label[1],
    #                       "\n%s"%label,transform=ax3.transAxes,color=col,
    #                       va='center',ha='center',
    #                       rotation= (a_theta*180/np.pi +90)%180. - 90)
    #     ax3.fill([xy[0]-length,xy[0]+length,xy[0]+length,xy[0]-length],
    #             [xy[1]-length,xy[1]-length,xy[1]+length,xy[1]+length],
    #             color='w',alpha=0.5,transform=ax3.transAxes)

    if autofmtdate:
        x = ax1.get_xticklabels()
        ax1.set_xticklabels(x, rotation=45, ha='right')
        if include_tidal:
            x = ax2.get_xticklabels()
            ax2.set_xticklabels(x, rotation=45, ha='right')
    fig.suptitle('Station: %s\nRun: %s' % (sta_label, run_label))
    fig.savefig(output_fig_fn, dpi=dpi)

    plt.close('all')
    
 