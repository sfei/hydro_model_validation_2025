import sys, os
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import pandas as pd
import shapely
from shapely.geometry import Polygon
import utm
import seaborn as sns
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from matplotlib.tri import Triangulation, LinearTriInterpolator

#cmap = sns.color_palette("rocket_r", as_cmap=True)
cmap='inferno'

# acceleration of gravity
g=9.81

# read grid
grid_fn = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/DFM_DELWAQ_wy2013-v24/wy2013-v24_waqgeom.nc'
grid = xr.open_dataset(grid_fn)
xcc = grid['FlowElemContour_x'].values
ycc = grid['FlowElemContour_y'].values
xc = grid['FlowElem_xcc'].values
yc = grid['FlowElem_ycc'].values
polys = []
for icc in range(len(xcc)):
    ind = xcc[icc,:]>0
    xcc1 = xcc[icc,ind]
    ycc1 = ycc[icc,ind]
    poly = Polygon([[xcc1[i],ycc1[i]] for i in range(len(xcc1))])
    polys.append(poly)
gdf_grid = gpd.GeoDataFrame(geometry=polys)
gdf_grid['depth'] = -grid['FlowElem_bl'].values + 0.950976 # convert meters above MLLW to meters below MSL
gdf_grid['navd'] = -grid['FlowElem_bl'].values + 0.018288 # MLLW is 0.06 ft below NAVD 88 which I think is the same as NGVD
gdf_grid['dum'] = 1
gdf_outer = gdf_grid.dissolve(by='dum')

# read friction coefficient (acutally manning's n)
friction_fn = '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/sfb_dfm/inputs-static/friction12e.xyz'
df = pd.read_csv(friction_fn,delim_whitespace=True,names=['x','y','z'])
x = df['x'].values
y = df['y'].values
#Cd = df['z'].values
n = df['z'].values

# interpolate n onto grid
triFn = Triangulation(x,y)
linTriFn = LinearTriInterpolator(triFn,n)
nc = np.nan * np.ones(len(xc))
for ic in range(len(xc)):
    nc[ic] = linTriFn(xc[ic],yc[ic])
#gdf_grid['friction'] = Cdc
gdf_grid['friction'] = nc

# find water depth at friction coefficient points and 
# compute bed roughness
H = np.zeros(len(n))
for i in range(len(n)):
    ind = np.argmin((xc-x[i])**2+(yc-y[i])**2)
    H[i] = gdf_grid.iloc[ind]['depth']
H[H<0] = 1e-7
#zo = 0.05*H*np.exp(-0.41 /np.sqrt(Cd))
zo = 0.05*H*np.exp(- 0.41* n**(-1)* H**(1/6)*g**(-1/2))

# also compute bed roughness from interpolated Cd field
#gdf_grid['zo'] = 0.05*gdf_grid['depth']*np.exp(-0.41 /np.sqrt(gdf_grid['friction']))
gdf_grid['zo'] = 0.05*gdf_grid['depth']*np.exp(- 0.41* gdf_grid['friction']**(-1)* gdf_grid['depth']**(1/6)*g**(-1/2))
gdf_grid['logzo'] = np.log10(gdf_grid['zo'])

# compute the ed gross 2009 bed roughness as well
gdf_grid['zo_gross'] = 2e-3
gdf_grid['zo_gross'].loc[gdf_grid['navd']>=1] = 1e-3
gdf_grid['zo_gross'].loc[gdf_grid['navd']>=4] = 4e-4
gdf_grid['zo_gross'].loc[gdf_grid['navd']>=8] = 1e-4 
gdf_grid['logzo_gross'] = np.log10(gdf_grid['zo_gross'])
fs=8


# plot friction coeff from xyz file
fig, ax = plt.subplots(figsize=(6.5,6.5),constrained_layout=True)
gdf_outer.plot(ax=ax,color='lightgray')
im = ax.scatter(x,y,c=n,cmap=cmap,s=5,vmin=0.015,vmax=0.027)
ax.axis('off')
axins = ax.inset_axes([0.05,0.9,0.25,0.02])
fig.colorbar(im,
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('Manning''s n (s/m$^{1/3}$)',fontsize=fs)
axins.set_xticks([0.016,0.020, 0.024])
axins.set_xticklabels(['0.016','0.020','0.024'],fontsize=fs)


fig.savefig(os.path.join('friction','Map_Friction.png'),dpi=300)

# zoom in
ax.axis((462142.74935411697, 654790.2862698915, 4103122.959506855, 4286384.289467992))

fig.savefig(os.path.join('friction','Map_Friction_Zoom.png'),dpi=300)


# plot interpolatated friction coefficient
fig1, ax1 = plt.subplots(figsize=(8.5,5.5),constrained_layout=True)
gdf_grid.plot(column='friction',ax=ax1,cmap=cmap,vmin=0.015,vmax=0.027,legend=True,legend_kwds={'label' : 'Manning''s n (s/m$^{1/3}$)', 'shrink' : 0.5})
ax1.axis('off')
fig1.savefig(os.path.join('friction','Map_Friction_Interp.png'),dpi=300)

# plot zo, computed from water depth and 10 sigma layers
fig, ax = plt.subplots(figsize=(6.5,5.5),constrained_layout=True)
gdf_outer.plot(ax=ax,color='lightgray')
im = ax.scatter(x,y,c=np.log10(zo),cmap=cmap,s=5,vmin=-6.5,vmax=-2.5)
ax.axis('off')
axins = ax.inset_axes([0.05,0.9,0.25,0.02])
fig.colorbar(im,
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('log10 zo (meters)',fontsize=fs)
axins.set_xticks([-6,-4,-2])
axins.set_xticklabels(['-6', '-4', '-2'],fontsize=fs)


fig.savefig(os.path.join('friction','Map_logZo.png'),dpi=300)

# zoom in
ax.axis((462142.74935411697, 654790.2862698915, 4103122.959506855, 4286384.289467992))

fig.savefig(os.path.join('friction','Map_logZo_Zoom.png'),dpi=300)


# plot interpolatated zo log
fig1, ax1 = plt.subplots(figsize=(8.5,5.5),constrained_layout=True)
gdf_grid.plot(column='logzo',ax=ax1,cmap=cmap,vmin=-6.5,vmax=-2.5,legend=True,legend_kwds={'label' : 'log10 zo (meters)', 'shrink' : 0.5})
ax1.axis('off')
fig1.savefig(os.path.join('friction','Map_logZo_Interp.png'),dpi=300)

# plot gross 2009 vs sfei
fig1, ax1 = plt.subplots(2,1,figsize=(8.5,11),constrained_layout=True)
gdf_grid.plot(column='logzo',ax=ax1[0],cmap=cmap,vmin=-6.5,vmax=-2.5,legend=True,legend_kwds={'label' : 'log10 zo (meters)', 'shrink' : 0.5})
ax1[0].axis('off')
ax1[0].set_title('SFEI Model')
gdf_grid.plot(column='logzo_gross',ax=ax1[1],cmap=cmap,vmin=-6.5,vmax=-2.5,legend=True,legend_kwds={'label' : 'log10 zo (meters)', 'shrink' : 0.5})
ax1[1].axis('off')
ax1[1].set_title('Gross (2009)')
fig1.savefig(os.path.join('friction','Map_logZo_Interp_Compare2Gross.png'),dpi=300)