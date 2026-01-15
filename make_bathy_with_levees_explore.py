
import sys, os
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import pandas as pd
import shapely
from shapely.geometry import Polygon, LineString, Point
import utm
import cmocean
import matplotlib as mpl
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from matplotlib.collections import PatchCollection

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

# read levee shapefile (this is SBlevees_tdk.pli snapped to the grid using GUI)
gdf_levee = gpd.read_file(os.path.join('levees','FlowFM_snapped_thd.shp'))

# read levee input file
levee_fn = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/sfb_dfm/inputs-static/SBlevees_tdk.pli'
with open(levee_fn,'r') as f:
    lines = f.readlines()
levee_dict = {}
xlevee = np.array([])
ylevee = np.array([])
zlevee = np.array([])
for iline, line in enumerate(lines):
    if 'L' in line:
        name = line.split()[0]
        nrows = int(lines[iline+1].split()[0])
        ncols = int(lines[iline+1].split()[1])
        x = np.zeros(nrows)
        y = np.zeros(nrows)
        z = np.zeros(nrows)
        for irow in range(nrows):
            x1, y1, z1, dum1, dum2 = lines[iline+2+irow].split()
            x[irow] = x1
            y[irow] = y1
            z[irow] = z1
        xlevee = np.concatenate([xlevee,x])
        ylevee = np.concatenate([ylevee,y])
        zlevee = np.concatenate([zlevee,z])
        levee_dict[name] = (x, y, z)

# add elevation to the snapped levee shapefile
gdf_levee['elev'] = np.nan
for ilev in range(len(gdf_levee)):
    xc, yc = gdf_levee.iloc[ilev]['geometry'].centroid.xy
    ic = np.argmin((xc-xlevee)**2+(yc-ylevee)**2)
    gdf_levee.loc[ilev,'elev'] = zlevee[ic]

# plot
axwins = [(579322.3730085121, 583019.5013246662, 4151166.8100061202, 4154593.5815898315),
(577401.052873156, 580729.3193755774, 4145056.4114170936, 4147909.2112763114),
(583342.3669159093, 589430.6876310868, 4145836.84176974, 4149178.3387203957),
(584694.0139365438, 589488.566499746, 4142431.4249734827, 4146678.028672319),
(588065.4687245382, 591859.4587012447, 4138962.72395946, 4143663.6947050085)]
subs = [(1,2), (1,2), (2,1), (1,2), (1,2)]
izoom = 0
for axwin, sub in zip(axwins,subs):

    axW = axwin[1]-axwin[0]
    axH = axwin[3]-axwin[2]

    if sub==(1,2):
        figW = 11
        figH = axH/axW*(figW/2)
    else:
        figH = 6
        figW = axW/axH*(figH/2)

    fig, ax = plt.subplots(sub[0],sub[1],figsize=(figW,figH),constrained_layout=True)
    gdf_grid.plot(ax=ax[0],color='lightgray')
    for name in levee_dict.keys():
        x,y,z = levee_dict[name]
        ax[0].plot(x,y,'k')
    gdf_levee.plot(ax=ax[0],edgecolor='r')
    ax[0].axis('off')
    ax[0].axis(axwin)
    ax[0].set_title('input levees are shown in black,\nsnapped levees are shown in red,\nand model grid is shown in grey/white')
    gdf_grid.plot(ax=ax[1],column='bedelev',vmin=-1,vmax=4,cmap='jet')
    gdf_levee.plot(ax=ax[1],column='elev',vmin=-1,vmax=4,cmap='jet',legend=True,legend_kwds={'label' : 'elevation (m above MLLW)'})
    ax[1].axis('off')
    ax[1].axis(axwin)
    ax[1].set_title('compare levee elevation\nto model bed elevation')
    fig.savefig(os.path.join('levees','snapped_levees_vs_grid_zoom%04d.png' % izoom),dpi=300)
    izoom+=1
