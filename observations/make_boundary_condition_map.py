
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

bc_path = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/bc_files'
source_path = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/source_files'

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

#NAPA +3000
#napa +1000
#yountville
#calistoga -1000
#st_helena -3000
#american -3000

# list of pli files
bc_files = os.listdir(bc_path)
trib_files = [file for file in bc_files if ('flow.pli' in file) ]
source_files = os.listdir(source_path)
potw_files = [file for file in source_files if ('.pli' in file) ]
text_dict = {
'CCOSTAC1' : (500, 0, 'left', 'baseline', -45),
'CCOSTAC2' : (500, 0, 'left', 'top', -45),
'CCOSTAC3' : (500, 0, 'left', 'baseline', -45),
'CCOSTAC4' : (0, -500, 'left', 'top', -45),
'CCOSTAW1' : (500, 0, 'left', 'baseline', 0),
'CCOSTAW2' : (500, 0, 'left', 'top', 0),
'CCOSTAW3' : (500, 0, 'left', 'top', 0),
'COYOTE' : (500, 0, 'left', 'baseline', 0),
'EBAYCc1' : (500, 0, 'left', 'baseline', 0),
'EBAYCc2' : (500, 0, 'left', 'baseline', 0),
'EBAYCc3' : (500, 0, 'left', 'top', 0),
'EBAYCc4' : (500, 0, 'left', 'top', 0),
'EBAYCc5' : (500, 0, 'left', 'baseline', 0),
'EBAYCc6' : (500, 0, 'left', 'baseline', 0),
'EBAYN1' : (500, 0, 'left', 'baseline', 0),
'EBAYN2' : (500, 0, 'left', 'baseline', 0),
'EBAYN3' : (500, 0, 'left', 'baseline', 0),
'EBAYN4' : (500, 0, 'left', 'top', 0),
'EBAYS' : (500, 0, 'left', 'baseline', 0),
'Jersey' : (500, 0, 'left', 'baseline', 0),
'MARINN' : (-500, 0, 'right', 'baseline', 0),
'MARINS1' : (-500, 0, 'right', 'baseline', 0),
'MARINS2' : (-500, 0, 'right', 'baseline', 0),
'MARINS3' : (-500, 0, 'right', 'baseline', 0),
'NAPA' : (-750, 0, 'right', 'baseline', 0),
'PENINSULb1' : (-500, 0, 'right', 'center', 45),
'PENINSULb2' : (-500, 0, 'right', 'baseline', 45),
'PENINSULb3' : (-500, 0, 'right', 'top', 45),
'PENINSULb4' : (-500, 0, 'right', 'baseline', 45),
'PENINSULb5' : (-500, 0, 'right', 'baseline', 45),
'PENINSULb6' : (-500, 0, 'right', 'baseline', 45),
'PENINSULb7' : (-500, 0, 'right', 'top', 45),
'PETALUMA' : (-500, 0, 'right', 'baseline', 0),
'RioVista' : (500, 0, 'left', 'baseline', 0),
'SCLARAVCc' : (500, 0, 'left', 'top', 0),
'SCLARAVW1' : (-500, 0, 'right', 'baseline', 45),
'SCLARAVW2' : (500, 500, 'left', 'center', 45),
'SCLARAVW3' : (-500, 0, 'right', 'center', 45),
'SCLARAVW4' : (-500, 0, 'right', 'top', 45),
'SCLARAVW5' : (500, 0, 'left', 'top', 0),
'SOLANOWa' : (500, 0, 'left', 'baseline', 0),
'SOLANOWb' : (500, 0, 'left', 'baseline', 0),
'SOLANOWc' : (500, 0, 'left', 'baseline', 0),
'SONOMA' : (-500, -2000, 'right', 'baseline', 0),
'UALAMEDA' : (500, 0, 'left', 'baseline', 0),
'USANLORZ' : (500, 0, 'left', 'baseline', 0),
'american' : (500, 0, 'left', 'top', 0),
'benicia' : (0, 1000, 'left', 'center', 90),
'burlingame' : (500, -4000, 'left', 'baseline', 0),
'calistoga' : (500, 1500, 'left', 'baseline', 0),
'cccsd' : (500, 0, 'left', 'top', -45),
'central_marin' : (500, 0, 'left', 'baseline', 0),
'ch' : (500, 0, 'left', 'top', 0),
'chevron' : (500, 500, 'left', 'baseline', 45),
'ddsd' : (500, 0, 'left', 'baseline', -45),
'ebda' : (500, 0, 'left', 'baseline', 0),
'ebmud' : (500, 0, 'left', 'baseline', 0),
'fs' : (500, 0, 'left', 'baseline', 0),
'lg' : (500, 0, 'left', 'baseline', 0),
'marin5' : (500, 500, 'left', 'baseline', 0),
'millbrae' : (500, -2000, 'left', 'baseline', 0),
'mt_view' : (0, -500, 'left', 'top', -45),
'napa' : (-500, -1000, 'right', 'baseline', 0),
'novato' : (500, 0, 'left', 'baseline', 0),
'palo_alto' : (500, 500, 'left', 'baseline', 45),
'petaluma' : (-500, 0, 'right', 'baseline', 0),
'phillips66' : (250, 500, 'left', 'baseline', 45),
'pinole' : (-500, 0, 'right', 'baseline', 0),
'rodeo' : (-500, 0, 'right', 'top', 0),
'san_jose' : (500, 0, 'left', 'baseline', 0),
'san_mateo' : (500, 0, 'left', 'baseline', 0),
'sasm' : (500, -1500, 'left', 'baseline', 0),
'sausalito' : (-500, 0, 'right', 'baseline', 0),
'sf_southeast' : (-500, 0, 'right', 'baseline', 0),
'sfo' : (500, 1500, 'left', 'baseline', 0),
'shell' : (250, -500, 'left', 'top', -45),
'sonoma_valley' : (-500, 0, 'right', 'baseline', 0),
'south_bayside' : (-500, 0, 'right', 'top', 45),
'south_sf' : (500, 0, 'left', 'baseline', 0),
'st_helena' : (500, 0, 'left', 'baseline', 0),
'sunnyvale' : (-500, 0, 'right', 'top', 45),
'tesoro' : (0, 1000, 'left', 'center', 90),
'treasure_island' : (-500, 0, 'right', 'top', 0),
'valero' : (0, 500, 'left', 'center', 90),
'vallejo' : (500, 0, 'left', 'baseline', 0),
'west_county_richmond' : (-500, 0, 'right', 'baseline', 0),
'yountville' : (500, 3000, 'left', 'baseline', 0) }

# plot
fig, ax = plt.subplots(figsize=(8.5,7), constrained_layout=True)
gdf_outer.plot(ax=ax, color='lightgray')
ax.axis('off')

# first read the Sea_ssh.pli
df = pd.read_csv(os.path.join(bc_path,'Sea_ssh.pli'), 
    header=1, delim_whitespace=True, names=['x','y','label'])
ax.plot(df['x'], df['y'], 'k--', linewidth=2, label='water surface boundary')

fs=8
ms = 3

name_list = []
for itr, trib_file in enumerate(trib_files):

    df = pd.read_csv(os.path.join(bc_path,trib_file), 
         header=1, delim_whitespace=True, names=['x','y','label'])

    name = trib_file.split('_')[0]
    name_list.append(name)

    if itr==0:
        ax.plot(df['x'], df['y'], 'k', linewidth=2, label='discharge boundary')
    else:
        ax.plot(df['x'], df['y'], 'k', linewidth=2)

    dx, dy, ha, va, rot = text_dict[name]
    ax.text(df['x'].mean()+dx, df['y'].mean()+dy, name, ha=ha, va=va, 
        rotation_mode='anchor', rotation=rot, fontsize=fs)

for ipo, potw_file in enumerate(potw_files):

    df = pd.read_csv(os.path.join(source_path,potw_file), 
         header=1, delim_whitespace=True, names=['x','y','label'])

    name = potw_file.split('.')[0]
    name_list.append(name)

    if len(df)==1:
        print('WARNING: %s only has one point' % potw_file)
        x = df.iloc[0]['x']
        y = df.iloc[0]['y']
    elif len(df)==2:
        x = df.iloc[1]['x']
        y = df.iloc[1]['y']

    dx, dy, ha, va, rot = text_dict[name]
    if ipo==0:
        ax.plot(x, y, 'ko', markersize=ms, label='point source boundary')
    else:
        ax.plot(x, y, 'ko', markersize=ms)
    ax.text(x+dx, y+dy, name, ha=ha, va=va, 
        rotation_mode='anchor', rotation=rot, fontsize=fs)

ax.legend(fontsize=fs,loc='center right')

fig.savefig('Map_Boundary_Conditions.png', dpi=300)

#plt.close('all')