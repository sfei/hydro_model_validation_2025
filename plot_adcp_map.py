import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import xarray as xr
import geopandas as gpd
from shapely.geometry import Polygon
import os, sys
import utm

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
fig, ax = plt.subplots(figsize=(6.5,5.5), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis('off')
for ist in range(len(station_list)):
	dx, dy, ha, va = st_dict[station_list[ist][:7]]
	ax.plot(x_list[ist], y_list[ist], 'k.')
	ax.text(x_list[ist]+dx, y_list[ist]+dy, station_list[ist][:7], ha=ha, va=va, fontsize=8)
ax.axis((524732.067448436, 615747.1933104572, 4146301.1892118044, 4223975.255665257))
fig.savefig(os.path.join('validation_plots','Velocity_Map_Station_Names.png'), dpi=300)
