
import sys
if not '/opt/software/rusty/stompy/newest_commit/stompy' in sys.path:
            sys.path.append('/opt/software/rusty/stompy/newest_commit/stompy')
import stompy.model.delft.dflow_model as dfm
import numpy as np
from stompy.grid import multi_ugrid, unstructured_grid
import matplotlib.pylab as plt
from matplotlib import colors
from matplotlib.gridspec import GridSpec
import xarray as xr
import geopandas as gpd
import dask_geopandas as dask_gpd
from shapely.geometry import Polygon, Point
import os, sys


if 0:

    # mdu file and grid
    mdu='/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2017-v24-hf/runs/wy2017-v24-hf/wy2017-v24-hf.mdu'

    # time window for computing residual circulation
    time_start = np.datetime64('2016-11-01')

    # time period for tracking flow, this is 29.53 days, twice the spring-neap period
    time_period = np.timedelta64(2551392,'s') 

    # time step in seconds for particle tracking
    dtp = 600

    # pick the initial position of the particle
    x0 = 566777.257106829
    y0 = 4165120.973190159

    # save folder
    outfolder = 'residual_circ'

    if 0:   # only do this once because it's time consuming

        # read map data
        model = dfm.DFlowModel.load(mdu)
        map_ds = model.map_dataset()

        # make a shapefile with the grid outline
        xcontour = map_ds['FlowElemContour_x'].values
        ycontour = map_ds['FlowElemContour_y'].values
        polys = []
        for ic in range(len(xcontour)):
            ind = np.logical_and(~np.isnan(xcontour[ic,:]), xcontour[ic,:]>0)
            xc = xcontour[ic,ind]
            yc = ycontour[ic,ind]
            poly = Polygon([[xc[i],yc[i]] for i in range(len(xc))])
            polys.append(poly)
        grid = gpd.GeoDataFrame(geometry=polys)
        grid['dum'] = 1
        grid_gdf = grid.dissolve(by='dum')
        grid_poly = grid_gdf['geometry'].iloc[0]

        # get grid coords
        xcc = map_ds['FlowElem_xcc'].values
        ycc = map_ds['FlowElem_ycc'].values
        ncc = len(xcc)

        # get time info 
        time = map_ds.time.values
        dtm = time[1]-time[0]

        # number of particle time steps between model time steps
        ntp = int ((dtm/np.timedelta64(1,'s')) / dtp)
    
        # get the time and velocities in this time window
        timem = map_ds.sel(time=slice(time_start, time_start+2*time_period))['time'].values
        ucx = map_ds.sel(time=slice(time_start, time_start+2*time_period))['ucx'].values.mean(axis=2)
        ucy = map_ds.sel(time=slice(time_start, time_start+2*time_period))['ucy'].values.mean(axis=2)

        # save this stuff
        np.savez(os.path.join(outfolder,'clipped_depthavg_velocities.npz'), timem=timem, ucx=ucx, ucy=ucy, 
            grid_gdf=grid_gdf, grid_poly=grid_poly,
            xcc=xcc, ycc=ycc, dtm=dtm, ntp=ntp, dtp=dtp, allow_pickle=True)

    

    else: # load the stuff that was computed above

        dataz = np.load(os.path.join(outfolder,'clipped_depthavg_velocities.npz'), allow_pickle=True)
        timem=dataz['timem'] 
        ucx=dataz['ucx']  
        ucx=dataz['ucx']  
        ucy=dataz['ucy']  
        grid_gdf=dataz['grid_gdf']  
        grid_poly=dataz['grid_poly'] 
        xcc=dataz['xcc']  
        ycc=dataz['ycc']   
        dtm=dataz['dtm']  
        ntp=dataz['ntp'] 


        # we are going to release a particle every hour for the spring neap cycle
        # and follow it for the period of one spring neap cycle
        # here we create a matrix with the indices of all those times
        # ... these are the initial times
        ntp = len(timem[timem<time_start+time_period])
        itp = np.zeros((ntp,ntp), dtype=int)
        itp[0,:] = np.arange(0,ntp)
        for irow in range(1,ntp):
            itp[irow,:] = itp[irow-1,:] + 1

        # initialize a matrix to track all the particle tracks

        # find the average (in time) velocity on the initial particle location
        d2 = (x0 - xcc)**2 + (y0 - ycc)**2
        ind0 = np.argmin(d2,axis=0)
        ux_avg = ucx[timei,ind0]
        uy_avg = ucy[timei,ind0]

        # make particle track matrix
        xp = np.zeros((ntm, ntm))
        yp = np.zeros((ntm, ntm))

        # initialize
        xp[0,:] = x0
        yp[0,:] = y0

        ncc = len(xcc)

        sys.exit()

        # loop through model time steps
        for itm in range(ntm):

            x1 = xp[itm,:].copy()
            y1 = yp[itm,:].copy()

            for itp in range(ntp):

                # find the distance squared between particles and model grid elemets
                # and get the corresponding grid indices
                d2 = ((np.tile(x1,(ncc,1)) - np.tile(xcc,(ntm,1)).transpose())**2 + 
                      (np.tile(y1,(ncc,1)) - np.tile(ycc,(ntm,1)).transpose())**2 )
                ind1 = np.argmin(d2,axis=0)

                # advance particle position with depth average velocity of nearest cell
                x2 = x1 + ucx[itm,ind1] * dtp
                y2 = y1 + ucy[itm,ind1] * dtp

                # find the points that have wandered outside the domain of the bay and put them back 
                # where they were the last time step
                points2 = dask_gpd.from_geopandas(
                          gpd.GeoDataFrame(geometry=gpd.points_from_xy(x2, y2)), npartitions=16)
                ind2 = ~points2.within(grid_poly)
                x2[ind2] = x1[ind2]
                y2[ind2] = y1[ind2]

                # advance in time
                x1 = x2.copy()
                y1 = y2.copy()

            xp[itm+1,:] = x1.copy()
            yp[itm+1,:] = y1.copy()

            # save intermediate result
            np.savez('residual_velocity_intermediate_time%06d.npz' % its, 
                time=timem, xp=xp, yp=yp, ux_avg=ux_avg, uy_avg=uy_avg)
            
            # now compute the average particle velocity based on the beginning and ending location
            ux_particle = (xp[-1,:] - xp[0,:]) / (time_period/np.timedelta64(1,'s'))
            uy_particle = (yp[-1,:] - yp[0,:]) / (time_period/np.timedelta64(1,'s'))       

            # save final result
            np.savez('residual_velocity_time%06d.npz' % its, 
                time=timem, xp=xp, yp=yp, ux_avg=ux_avg, uy_avg=uy_avg, 
                ux_particle=ux_particle, uy_particle=uy_particle)

if 1:

    data = np.load('residual_velocity_intermediate_time000000.npz')
    time = data['time']
    xp = data['xp']
    yp = data['yp']
    ux_avg = data['ux_avg']
    uy_avg = data['uy_avg']

    time_period = np.timedelta64(2551392,'s') 

    ux_particle = (xp[-1,:] - xp[0,:]) / (time_period/np.timedelta64(1,'s'))
    uy_particle = (yp[-1,:] - yp[0,:]) / (time_period/np.timedelta64(1,'s'))   

    fig, ax = plt.subplots()
    ax.quiver(xp[0,:], yp[0,:], ux_avg, uy_avg, color='r')
    ax.quiver(xp[0,:], yp[0,:], ux_particle, uy_particle, color='k')