
import sys, os
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon
import utm
import adjustText

markers = ['v','^','<','>','s','p','*','X','d','P','+','o','v','^','<','>','s','p','*','X','d','P','+']

fs = 10
ms = 10

# read grid
grid_fn = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/DFM_DELWAQ_wy2013-v24/wy2013-v24_waqgeom.nc'
grid = xr.open_dataset(grid_fn)
xcc = grid['FlowElemContour_x'].values
ycc = grid['FlowElemContour_y'].values
polys = []
for icc in range(len(xcc)):
    ind = xcc[icc,:]>0
    xcc1 = xcc[icc,ind]
    ycc1 = ycc[icc,ind]
    poly = Polygon([[xcc1[i],ycc1[i]] for i in range(len(xcc1))])
    polys.append(poly)
gdf_grid = gpd.GeoDataFrame(geometry=polys)
gdf_grid['bedelev'] = grid['FlowElem_bl'].values
gdf_grid['dum'] = 1
gdf_outer = gdf_grid.dissolve(by='dum')

# peterson cruise coords
obs_coor_fn = os.path.join('peterson_cruise','usgs_transect_station_coords.csv')
df = pd.read_csv(obs_coor_fn,sep='\t')
peterson_station_info = {}
for i in range(len(df)):
    peterson_station_info[int(df.iloc[i]['Station'])] = {'name' : df.iloc[i]['Location'],
                                                         'lat' : df.iloc[i]['Latitude (degrees)'],
                                                         'lon' : df.iloc[i]['Longitude (degrees)']}
peterson_list = [649, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
peterson_dx   = {649 : 250, 2 : 1500, 3 : 250, 4 : 250, 5 : 250, 6 : 250, 7 : 250, 8 : 250, 9 : 250, 10 : 250, 11 : 250, 12 : 250, 13 : 250, 14 : 750, 15 : 750, 16 : 750, 17 : 750, 18 : 750, 20 : 750, 21 : 750, 22 : 750, 23 : 750, 24 : 750, 25 : 750, 26 : 750, 27 : 750, 28 : 750, 29 : 750, 30 : 750, 
                 31 : 750, 32 : 750, 33 : 750, 34 : 750, 35 : 750, 36 : 750}
peterson_dy   = {649 : 250, 2 : 0, 3 : 250, 4 : 250, 5 : 250, 6 : 250, 7 : 250, 8 : 250, 9 : 250, 10 : 250, 11 : 250, 12 : 250, 13 : 250, 14 : 0, 15 : 0, 16 : 0, 17 : 0, 18 : 0, 20 : 0, 21 : 0, 22 : 0, 23 : 0, 24 : 0, 25 : 0, 26 : 0, 27 : 0, 28 : 0, 29 : 500, 30 : 0, 
                 31 : 1250, 32 : 500, 33 : 0, 34 : 0, 35 : 0, 36 : -1000}
peterson_rot  = {649 : 45, 2 : 45, 3 : 45, 4 : 45, 5 : 45, 6 : 45, 7 : 45, 8 : 45, 9 : 45, 10 : 45, 11 : 45, 12 : 45, 13 : 45, 14 : 0, 15 : 0, 16 : 0, 17 : 0, 18 : 0, 20 : 0, 21 : 0, 22 : 0, 23 : 0, 24 : 0, 25 : 0, 26 : 0, 27 : 0, 28 : 0, 29 : 0, 30 : 0, 31 : 0, 32 : 0, 33 : 0, 34 : 0, 35 : 0, 36 : 0}



#fig, ax = plt.subplots(figsize=(8.5,6.5), constrained_layout=True)
fig, ax = plt.subplots(figsize=(9.35,7.15), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
#ax.axis((545061.6901426289, 609717.085461434, 4145198.5999768595, 4220266.37402299))
ax.axis('off')

for ist, st in enumerate(peterson_list):
    name = peterson_station_info[st]['name']
    lat = peterson_station_info[st]['lat']
    lon = peterson_station_info[st]['lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)
    if ist==0:
        ax.plot(x,y,'ko',markersize=5,fillstyle='none',label='USGS Peterson Cruise\nSampling Site')
    else:
        ax.plot(x,y,'ko',markersize=5,fillstyle='none')
    #ax.text(x+peterson_dx[st],y+peterson_dy[st],'%d' % st, fontsize=fs, rotation=peterson_rot[st])


# water level stationsa
noaa_list = [9415020 ,9414290,9414750 ,9414523,9414863,9415102,9415144]
noaa_station_info = {9415020 : {'name' : 'Point Reyes', 
                           'lat' : 37.994200, 
                           'lon' : -122.973600},
                9414290 : {'name' : 'San Francisco',
                           'lat' : 37+48.4/60,
                           'lon' : -(122+28.0/60)},
                9414750 : {'name' : 'Alameda', 
                           'lat' : 37.772000, 
                           'lon' : -122.300300},
                9414523 : {'name' : 'Redwood City', 
                           'lat' : 37.506800, 
                           'lon' : -122.211900},
                9414863 : {'name' : 'Richmond', 
                           'lat' : 37.928300,
                           'lon' : -122.400000},
                9415102 : {'name' : 'Martinez-Amorco',
                           'lat'  : 38.035,
                           'lon'  : -122.125},
                9415144 : {'name' : 'Port Chicago', 
                           'lat' : 38.056000, 
                           'lon' : -122.039500} }

# usgs mooring stations
usgs_list = ['11455780','375607122264701',"374938122251801","11162765","373015122071000"]
usgs_station_info={
    "11455780":dict(name='USGS Suisun Bay at Benicia Bridge',
                    lon = -(122 + 7/60 + 32/3600),
                    lat = 38 +2/60 +42/3600),
    "11162765":dict(name='USGS San Mateo Bridge',
                    lon=-(122 + 14/60. + 59/3600.),
                    lat=37+35/60.+4/3600.,
                    elev_mab=13.4),  # elev_mab is elevation in meters above bottom
    "374938122251801":dict(name='USGS Alcatraz',
                           lon=-122.4216956,#-(122+25/60.+18/3600.), # 122.42166666666667
                           lat=37.8272224,#37+49/60.+38/3600., # 37.827222222222225
                           depth_mbmllw=1.63 ),  #elev_mab=3.3),
    "375607122264701":dict(name='USGS Richmond-San Rafael Bridge',
                           lon=-(122+26/60.+47/3600.),
                           lat=37+56/60.+7/3600.,
                           elev_mab=9.1 ),
    "373015122071000":dict(name='USGS Dumbarton Bridge',
                           lon=-(122+7/60.+10/3600.), 
                           lat=37+30/60.+7/3600.,
                           elev_mab=7.62)}

# sfei mooring stations
sfei_list = ["SM", "SHL", "HAY", "SLM", "DMB"]
sfei_station_info = {
    "DMB":dict(name='SFEI Dumbarton Bridge',
               lat=37.50417,
               lon=-122.11944,
               depth_mbmllw=1.5),#elev_mab=12.65),
    "SM":dict(name='SFEI San Mateo Bridge',
              lat=37.58444,
              lon=-122.24889,
              depth_mbmllw=2.7),#elev_mab=22.25),
    "SHL":dict(name='SFEI Shoal',
               lat=37.63079,
               lon=-122.2432,
               depth_mbs=0.9), # depth_mbs = depth in meters below surface
    "HAY":dict(name='SFEI Hayward',
               lat=37.61174,
               lon=-122.2012,
               depth_mbmllw=1.2),#elev_mab=0.45),
    "SLM":dict(name='SFEI San Leandro Marina',
               lat=37.6742,
               lon=-122.2178,
               depth_mbmllw=1.0),#elev_mab=1.3)
    }
imarker = 0
for st in noaa_list:
    name = noaa_station_info[st]['name']
    lat = noaa_station_info[st]['lat']
    lon = noaa_station_info[st]['lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)
    #ax.plot(x,y,'ko',markersize=3)
    #ax.text(x+750, y,'%d: %s' % (st,name), fontsize=12)
    ax.plot(x,y,markers[imarker],color='k',markersize=ms, label='NOAA %s (%s)'%(name,st))
    imarker += 1

imarker=0
for st in usgs_list:
    name = usgs_station_info[st]['name']#.replace('USGS ','')
    lat = usgs_station_info[st]['lat']
    lon = usgs_station_info[st]['lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)

    ax.plot(x,y,markers[imarker],color='k',fillstyle='none',markersize=ms, label='%s\n(%s)'%(name,st))
    imarker += 1
    #ax.plot(x,y,'ko',markersize=3)
    #ax.text(x+750, y,'%s:\n%s' % (st,name), fontsize=fs)

for st in sfei_list:
    name = sfei_station_info[st]['name']#.replace('SFEI ','')
    lat = sfei_station_info[st]['lat']
    lon = sfei_station_info[st]['lon']
    x, y, sfei, dum2 = utm.from_latlon(lat, lon)

    ax.plot(x,y,markers[imarker],color='k',fillstyle='none',markersize=ms,label='%s (%s)' % (name,st))
    imarker += 1
    #ax.plot(x,y,'ko',markersize=3)
    #if st in ['GL','POND']:
    #    dy=-750
    #else:
    #    dy=0
    #ax.text(x+750, y+dy,'%s: %s' % (st,name), fontsize=fs)

ax.legend(loc='lower left',fontsize=fs)

fig.savefig('Map_Validation_Stations.png',dpi=300)

