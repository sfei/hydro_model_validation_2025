
import sys, os
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon
import utm
import adjustText

markers = ['o','v','^','<','>','s','p','*','X','d','P','+','o','v','^','<','>','s','p','*','X','d','P','+']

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
obs_coor_fn = os.path.join('observations','peterson_cruise','usgs_transect_station_coords.csv')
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

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((530448.126397156, 615609.8398167816, 4137640.771463666, 4236757.555569701))
ax.axis('off')
for st in peterson_list:
    name = peterson_station_info[st]['name']
    lat = peterson_station_info[st]['lat']
    lon = peterson_station_info[st]['lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)
    ax.plot(x,y,'ko',markersize=3)
    ax.text(x+peterson_dx[st],y+peterson_dy[st],'%d: %s' % (st,name), 
            rotation=peterson_rot[st], fontsize=10)
fig.suptitle('USGS Peterson Station Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_peterson.png'), dpi=300)

# water level stationsa
noaa_list = [9415020, 9414290, 9414863, 9414750, 9414523, 9415102, 9415144]
noaa_station_info = {9415020 : {'Name' : 'Point Reyes', 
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

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
#ax.axis((530448.126397156, 615609.8398167816, 4137640.771463666, 4236757.555569701))
ax.axis('off')
for st in noaa_list:
    name = noaa_station_info[st]['Name']
    lat = noaa_station_info[st]['Lat']
    lon = noaa_station_info[st]['Lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)
    ax.plot(x,y,'ko',markersize=3)
    ax.text(x+750, y,'%d: %s' % (st,name), fontsize=12)
fig.suptitle('NOAA Station Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_noaa.png'), dpi=300)


# usgs mooring stations
usgs_list = ["11455780",'375607122264701',"374938122251801","11162765","373015122071000"]
usgs_station_info={
    "11455780":dict(name='USGS Benicia Bridge',
                    lon = -(122 + 7/60 + 32/3600),
                    lat = 38 +2/60 +42/3600,
                    elev_mab = 21.6408),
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

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((529525.5683544634, 611814.6516046812, 4140722.987421871, 4235659.918382274))
ax.axis('off')
for st in usgs_list:
    name = usgs_station_info[st]['name'].replace('USGS ','')
    lat = usgs_station_info[st]['lat']
    lon = usgs_station_info[st]['lon']
    x, y, dum1, dum2 = utm.from_latlon(lat, lon)
    ax.plot(x,y,'ko',markersize=3)
    ax.text(x+750, y,'%s:\n%s' % (st,name), fontsize=12)
fig.suptitle('USGS Mooring Station Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_usgs.png'), dpi=300)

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

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((553252.0092520176, 593946.9063253672, 4138402.826656203, 4171660.790784861))
ax.axis('off')
for st in sfei_list:
    name = sfei_station_info[st]['name'].replace('SFEI ','')
    lat = sfei_station_info[st]['lat']
    lon = sfei_station_info[st]['lon']
    x, y, sfei, dum2 = utm.from_latlon(lat, lon)
    ax.plot(x,y,'ko',markersize=3)
    if st in ['GL','POND']:
        dy=-750
    else:
        dy=0
    ax.text(x+750, y+dy,'%s: %s' % (st,name), fontsize=12)
fig.suptitle('SFEI Mooring Station Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_sfei.png'), dpi=300)


# adcp stations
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

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((523114.77338417276, 560619.4999688587, 4161006.033022569, 4191261.946906013))
ax.axis('off')
txt_list = []
for adcp_file in coastal_adcps:
    obs_data_fn = os.path.join('observations','noaa_adcp',adcp_file)
    dat = xr.open_dataset(obs_data_fn)
    x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
    adcp_name = adcp_file.replace('.nc','').replace('-2012','').replace('-2013','')
    ax.plot(x,y,'ko',markersize=3)
    txt = ax.text(x, y,adcp_name, fontsize=10)
    txt_list.append(txt)
adjustText.adjust_text(txt_list)
fig.suptitle('NOAA ADCP Location Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_adcp_coastal.png'), dpi=300)

fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((543466.5147919797, 570256.8746109653, 4178755.0169255496, 4203779.822945576))
ax.axis('off')
txt_list = []
for adcp_file in central_adcps:
    obs_data_fn = os.path.join('observations','noaa_adcp',adcp_file)
    dat = xr.open_dataset(obs_data_fn)
    x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
    adcp_name = adcp_file.replace('.nc','').replace('-2012','').replace('-2013','')
    ax.plot(x,y,'ko',markersize=3)
    txt = ax.text(x, y,adcp_name, fontsize=10)
    txt_list.append(txt)
adjustText.adjust_text(txt_list)
fig.suptitle('NOAA ADCP Location Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_adcp_central.png'), dpi=300)


fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((552267.6070739496, 595760.4832814005, 4138944.4291492244, 4174715.7440010044))
ax.axis('off')
txt_list = []
for adcp_file in south_adcps:
    obs_data_fn = os.path.join('observations','noaa_adcp',adcp_file)
    dat = xr.open_dataset(obs_data_fn)
    x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
    adcp_name = adcp_file.replace('.nc','').replace('-2012','').replace('-2013','')
    ax.plot(x,y,'ko',markersize=3)
    txt = ax.text(x, y,adcp_name, fontsize=10)
    txt_list.append(txt)
adjustText.adjust_text(txt_list)
fig.suptitle('NOAA ADCP Location Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_adcp_south.png'), dpi=300)


fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis((548861.2854994161, 615747.1933104572, 4199598.136845758, 4231033.356088344))
ax.axis('off')
txt_list = []
for adcp_file in north_adcps:
    obs_data_fn = os.path.join('observations','noaa_adcp',adcp_file)
    dat = xr.open_dataset(obs_data_fn)
    x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
    adcp_name = adcp_file.replace('.nc','').replace('-2012','').replace('-2013','')
    ax.plot(x,y,'ko',markersize=3)
    txt = ax.text(x, y,adcp_name, fontsize=10)
    txt_list.append(txt)
adjustText.adjust_text(txt_list)
fig.suptitle('NOAA ADCP Location Map')
fig.savefig(os.path.join('validation_plots','validation_station_map_adcp_north.png'), dpi=300)

# adcp statistics
df = pd.read_csv(os.path.join('validation_stats','adcp_principal_validation.csv'))
x_list = []
y_list = []
station_list = []
for i in range(len(df)):
    station = df.iloc[i]['Station']
    # open data file to get coordinates
    try:
        dat = xr.open_dataset(os.path.join('observations','noaa_adcp',station[:7] + '-2012.nc'))
    except:
        dat = xr.open_dataset(os.path.join('observations','noaa_adcp',station[:7] + '-2013.nc'))
    x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
    x_list.append(x)
    y_list.append(y)
    station_list.append(station)

st_dict = { #(dx, dy, ha, va)
 'SFB1301' : (1000,0,'left','baseline'),
 'SFB1302' : (1000,0,'left','baseline'),
 'SFB1304' : (1000,0,'left','top'), #
 'SFB1305' : (1000,0,'left','baseline'),
 'SFB1306' : (1000,0,'left','baseline'),
 'SFB1307' : (1000,0,'left','baseline'),
 'SFB1308' : (1000,0,'left','baseline'),
 'SFB1202' : (1000,0,'left','baseline'),
 'SFB1215' : (1000,0,'left','baseline'),
 'SFB1216' : (1000,0,'left','baseline'),
 'SFB1217' : (1000,0,'left','baseline'),
 'SFB1218' : (1000,0,'left','baseline'),
 'SFB1219' : (1000,0,'left','baseline'),
 'SFB1309' : (1000,0,'left','baseline'),
 'SFB1310' : (1000,0,'left','center'), #
 'SFB1311' : (1000,0,'left','baseline'),
 'SFB1312' : (1000,0,'left','baseline'),
 'SFB1201' : (1000,0,'left','baseline'),
 'SFB1220' : (1000,0,'left','top'), #
 'SFB1221' : (1000,0,'left','baseline'),
 'SFB1222' : (1000,0,'left','baseline'),
 'SFB1223' : (1000,0,'left','baseline'),
 'SFB1313' : (-1000,0,'right','baseline'), #
 'SFB1314' : (1000,-1000,'left','top'),
 'SFB1315' : (1000,-1000,'left','top'),
 'SFB1316' : (-1000,0,'right','baseline'),
 'SFB1317' : (-1000,0,'right','baseline'),
 'SFB1318' : (0,2000,'left','baseline'),
 'SFB1319' : (1000,500,'left','baseline'),
 'SFB1320' : (1000,-1000,'left','top'),
 'SFB1322' : (1000,0,'left','baseline'),
 'SFB1323' : (0,1000,'right','baseline'),
 'SFB1324' : (-1000,0,'right','top'),
 'SFB1325' : (0,-500,'right','top'),
 'SFB1326' : (0,0,'left','baseline'),
 'SFB1327' : (0,-1000,'right','top'),
 'SFB1328' : (0,-1000,'left','top'),
 'SFB1329' : (1000,1000,'left','baseline'),
 'SFB1330' : (-1000,0,'right','baseline'),
 'SFB1331' : (1000,0,'left','center'),
 'SFB1332' : (1000,0,'left','baseline')}

# plot
fig, ax = plt.subplots(figsize=(8.5,11), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis('off')
for ist in range(len(station_list)):
    dx, dy, ha, va = st_dict[station_list[ist][:7]]
    ax.plot(x_list[ist], y_list[ist], 'k.')
    ax.text(x_list[ist]+dx, y_list[ist]+dy, station_list[ist][:7], ha=ha, va=va, fontsize=8)
ax.axis((524732.067448436, 615747.1933104572, 4146301.1892118044, 4223975.255665257))
fig.savefig(os.path.join('validation_plots','validation_station_map_adcp_ALL.png'), dpi=300)