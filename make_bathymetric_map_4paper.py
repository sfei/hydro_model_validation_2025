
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

# edgecolor and linewidth
ec = 'w'
ew0 = 0.01
ew1 = 0.1

max_levee_dist = 0 # filter out parts of levees more than this distance from bay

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

# use only levees that intersect the grid
levee_dict_1 = {}
poly_outer = gdf_outer['geometry'].iloc[0]
for name in levee_dict.keys():
    x, y, z = levee_dict[name]
    if len(x)>2:
        poly = Polygon([[x1,y1] for x1,y1 in zip(x,y)])
    else:
        poly = LineString([[x1,y1] for x1,y1 in zip(x,y)])
    if poly.intersects(poly_outer):
        levee_dict_1[name] = levee_dict[name]

# now trim the polygons leaving only the x,y points close to the bay
levee_dict_2 = {}
for name in levee_dict_1.keys():
    x, y, z = levee_dict_1[name]
    x2 = x.copy()
    y2 = y.copy()
    z2 = z.copy()
    for ixy in range(len(x)):
        dist = poly_outer.distance(Point((x[ixy],y[ixy])))
        if dist>max_levee_dist:
            x2[ixy]=np.nan
            y2[ixy]=np.nan
            z2[ixy]=np.nan
    levee_dict_2[name] = (x2,y2,z2)

# plot the names of the levees
fig10,ax10=plt.subplots()
gdf_outer.plot(ax=ax10,color='gray')
for name in levee_dict_2.keys():
    x,y,z = levee_dict_2[name]
    xc=np.nanmean(x)
    yc=np.nanmean(y)
    ax10.plot(x,y,'k')
    ax10.text(xc,yc,name)

# list of levees to omit from plot
omit_list = ['L171','L172','L170','L135','L143','L105','L104',
'L005','L082','L084','L090','L078','L069','L070','L019','L065','L017']

levee_dict_3 = {}
for name in levee_dict_2.keys():
    if not name in omit_list:
        x,y,z = levee_dict_2[name]
        if name=='L083':
            ind = x>586750
            x=x[ind]
            y=y[ind]
            z=z[ind]
        if name=='L025':
            ind = np.logical_and(np.logical_and(x>=590658.2100413769, x<=591629.8036867805), 
                  np.logical_and(y>=4138999.474824748, y<=4140563.7405938483))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
            ind = np.logical_and(np.logical_and(x>=591227.32981909359, x<=592061.400743321), 
                  np.logical_and(y>=4140920.405490917, y<=4141796.784360577))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
            ind = np.logical_and(np.logical_and(x>=590112.4676921968, x<=590487.0944354328), 
                  np.logical_and(y>=4142061.1675886107, y<=4142370.3833131865))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
        if name=='L024':
            ind = np.logical_and(np.logical_and(x>=590107.0375598687, x<=590285.3119636796), 
                  np.logical_and(y>=4141063.4701688355, y<=4141695.5339641655))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
            ind = np.logical_and(np.logical_and(x>=590237.5678870638, x<=590326.4048314539), 
                  np.logical_and(y>=4140916.3592095766, y<=4141090.252802851))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
            ind = np.logical_and(np.logical_and(x>=590381.6872980521, x<=590430.7548445306), 
                  np.logical_and(y>=4140651.123106536, y<=4140705.223221884))
            x=x[~ind]
            y=y[~ind]
            z=z[~ind]
            ind = y>4140624.30885498
            x=x[ind]
            y=y[ind]
            z=z[ind]

        levee_dict_3[name] = (x,y,z)

# plot the names of the levees
fig11,ax11=plt.subplots()
gdf_outer.plot(ax=ax11,color='gray')
for name in levee_dict_3.keys():
    if not name in omit_list:
        x,y,z = levee_dict_3[name]
        xc=np.nanmean(x)
        yc=np.nanmean(y)
        ax11.plot(x,y,'k')
        ax11.text(xc,yc,name)

fs = 8

# whole bay
fig1, ax1 = plt.subplots(figsize=(6.5,5), constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -30
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax1, column='bedelev', cmap=cmap, linewidth=ew0, edgecolor=ec, 
    vmin=vmin, vmax=vmax)
ax1.axis((488097.59153069224, 610326.7726117172, 4136484.983560635, 4233353.688294916))
ax1.axis('off')
ax1.plot([500000,510000],[4220000,4220000],'k',linewidth=4)
ax1.text(505000,4220000+2000,'10 km',fontsize=fs,ha='center',va='baseline')
for name in levee_dict_3.keys():
    x, y, z = levee_dict_3[name]
    ax1.plot(x, y, 'k', linewidth=0.5)
axins = ax1.inset_axes([0.65,0.6,0.3,0.02])
fig1.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
axins.set_xticks([-30,-25,-20,-15,-10,-5,0,5])
axins.set_xticklabels(['-30','-25','-20','-15','-10','-5','0','5'],fontsize=fs)
fig1.savefig(os.path.join('maps','Map_Grid_and_Bathymetry.png'),dpi=300)


# add labels
ax1.text(560100,4165100,'South Bay',fontsize=fs)
ax1.text(554900,4190000,'Central\nBay',fontsize=fs)
ax1.text(548300,4213200,'San Pablo\nBay',fontsize=fs)
ax1.text(580100,4209200,'Suisun Bay',fontsize=fs)
ax1.text(609800,4214600,'Sacramento\nRiver',fontsize=fs)
#ax1.text(610300,4206400,'San\nJoaquin\nRiver',fontsize=fs)
ax1.text(610300,4204400,'San\nJoaquin\nRiver',fontsize=fs)
ax1.text(525500,4230700,'Petaluma\nRiver',fontsize=fs)
ax1.text(546100,4231800,'Sonoma\nRiver',fontsize=fs)
ax1.text(562000,4228200,'Napa\nRiver',fontsize=fs)
ax1.text(544800,4178000,'Golden\nGate',fontsize=fs)
ax1.plot([546272,547400],[4184300,4182900],'k')
#ax1.text(572500,4135300,'Lower\nSouth\nBay',fontsize=fs)
ax1.text(570500,4139300,'Lower\nSouth\nBay',fontsize=fs)
ax1.text(581000,4156200,'Alameda\nCreek',fontsize=fs)

fig1.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Labeled.png'),dpi=300)


# lower south bay
fig2, ax2 = plt.subplots(figsize=(6.5,5.25), constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -10
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax2, column='bedelev', cmap=cmap, linewidth=ew1, edgecolor=ec, 
    vmin=vmin, vmax=vmax)
ax2.axis((573776.1510986197, 594734.376646895, 4138887.9699644735, 4154983.760485309))
ax2.axis('off')
ax2.plot([587500,592500],[4153000,4153000],'k',linewidth=4)
ax2.text(590000,4153000+500,'5 km',fontsize=fs,ha='center',va='baseline')
for name in levee_dict_3.keys():
    x, y, z = levee_dict_3[name]
    ax2.plot(x, y, 'k', linewidth=0.5)
axins = ax2.inset_axes([0.05,0.1,0.3,0.02])
fig2.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
axins.set_xticks([-10,-5, 0, 5])
axins.set_xticklabels(['-10','-5','0','5'],fontsize=fs)
fig2.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Zoom.png'),dpi=300)

ax2.text(592000,4141190,'Guadalupe\nRiver',fontsize=fs)
ax2.text(593260,4146000,'Coyote\nCreek',fontsize=fs)

# palo alto potw (from .pli file)
ax2.plot(578486.488321, 4146661.35511, 'k.')
ax2.text(578486.488321-150, 4146661.35511-150, 'Palo Alto\nWWTP',
    ha='right',va='top', fontsize=fs)
# sunnyvale
ax2.plot(587111.724079, 4141950.38179, 'k.') 
ax2.text(587111.724079-150, 4141950.38179-150, 'Sunnyvale\nWWTP',
    ha='right',va='top', fontsize=fs) 
# san jose
ax2.plot(592324.700567, 4143886.88362, 'k.')   
ax2.text(592324.700567+150, 4143886.88362-150, 'San Jose\nWWTP',
    ha='left',va='top', fontsize=fs)   

ax2.text(584380,4143830,'Guadalupe\nSlough',
    ha='right',va='top',fontsize=fs)
ax2.plot([584380,584930],[4143830,4144380],'k',linewidth=0.5)
ax2.text(588270,4144730,'Alviso\nSlough',
    ha='left',va='baseline',fontsize=fs)
ax2.text(587940,4150400,'Mowry\nSlough',
    ha='left',va='top',fontsize=fs)
ax2.text(582140,4154760,'Newark\nSlough',
    ha='left',va='top',fontsize=fs)



fig2.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Zoom_Labels.png'),dpi=300)


# south bay with levees
fig3, ax3 = plt.subplots(figsize=(8.5,9), constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -15
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax3, column='bedelev', cmap=cmap, linewidth=ew1,  edgecolor=ec, 
    vmin=vmin, vmax=vmax)
ax3.axis((565003.8109154027, 593289.7853514252, 4138556.963675793, 4172344.1919454676))
ax3.axis('off')
ax3.plot([566730,571730],[4144000,4144000],'k',linewidth=4)
ax3.text(569230,4144000+500,'5 km',fontsize=fs,ha='center',va='baseline')
axins = ax3.inset_axes([0.65,0.9,0.3,0.02])
fig3.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
axins.set_xticks([-15,-10,-5,0,5])
axins.set_xticklabels(['-15','-10','-5','0','5'],fontsize=fs)
vmin1 = -1
vmax1 = 5
norm1 = mpl.colors.Normalize(vmin=vmin1, vmax=vmax1)
cmap1 = cmocean.cm.matter
for name in levee_dict_3.keys():
    x, y, z = levee_dict_3[name]
    ax3.scatter(np.array(x), np.array(y), c=np.array(z), 
        s=0.5, vmin=vmin1, vmax=vmax1, cmap=cmap1, rasterized=True)
axins1 = ax3.inset_axes([0.65,0.75,0.3,0.02])
fig3.colorbar(mpl.cm.ScalarMappable(norm=norm1, cmap=cmap1),
             cax=axins1,
             shrink=0.5, aspect=50, orientation='horizontal')
axins1.set_xlabel('levee elevation\n(meters above NAVD88)',fontsize=fs)

fig3.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_and_Levees.png'),dpi=300)

#####################################
# now redo same plots with sources and tribs
#####################################

plt.close('all')

ax_wholebay = (488097.59153069224, 610326.7726117172, 4136484.983560635, 4233353.688294916)
ax_southbay = (573776.1510986197, 594734.376646895, 4138887.9699644735, 4154983.760485309)

ms1=2
ms2=5
LW=0.2

def is_point_inside(x,y,ax):

    isit = np.logical_and(np.logical_and(x>=ax[0],x<=ax[1]),
                          np.logical_and(y>=ax[2],y<=ax[3]))

    return isit

# whole bay
fig1, ax1 = plt.subplots(figsize=(6.5,5), constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -30
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax1, column='bedelev', cmap=cmap, linewidth=ew0, edgecolor=ec, 
    vmin=vmin, vmax=vmax)
ax1.axis(ax_wholebay)
ax1.axis('off')
ax1.plot([500000,510000],[4220000,4220000],'k',linewidth=4)
ax1.text(505000,4220000+2000,'10 km',fontsize=fs,ha='center',va='baseline')
for name in levee_dict_3.keys():
    x, y, z = levee_dict_3[name]
    ax1.plot(x, y, 'k', linewidth=0.5)
axins = ax1.inset_axes([0.65,0.6,0.3,0.02])
fig1.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
axins.set_xticks([-30,-25,-20,-15,-10,-5,0,5])
axins.set_xticklabels(['-30','-25','-20','-15','-10','-5','0','5'],fontsize=fs)

axZ = (569484.14000373, 573535.7537627269, 4152250.1791397384, 4156748.662063331)
widthIN = 0.3
heightIN = widthIN * (axZ[3]-axZ[2])/(axZ[1]-axZ[0])
axIN = (0.85, 0.10, widthIN, heightIN)

axin1 = ax1.inset_axes(axIN)
gdf_grid.plot(ax=axin1, column='bedelev', cmap=cmap, linewidth=ew1, edgecolor='k', 
    vmin=vmin, vmax=vmax)
axin1.axis(axZ)
axin1.axis('off')
axin1.plot([axZ[0], axZ[1], axZ[1], axZ[0], axZ[0]], [axZ[2], axZ[2], axZ[3], axZ[3], axZ[2]], 'k')
ax1.plot([axZ[0], axZ[1], axZ[1], axZ[0], axZ[0]], [axZ[2], axZ[2], axZ[3], axZ[3], axZ[2]], 'k', linewidth=0.5)

# add labels
ax1.text(560100,4165100,'South Bay',fontsize=fs)
ax1.text(554900,4190000-500,'Central\nBay',fontsize=fs)
ax1.text(548300,4213200,'San Pablo\nBay',fontsize=fs)
ax1.text(580100,4209200,'Suisun Bay',fontsize=fs)
ax1.text(609800,4214600,'Sacramento\nRiver',fontsize=fs)
#ax1.text(610300,4206400,'San\nJoaquin\nRiver',fontsize=fs)
ax1.text(610300,4204400,'San\nJoaquin\nRiver',fontsize=fs)
ax1.text(525500-500,4230700,'Petaluma\nRiver',fontsize=fs)
ax1.text(546100,4231800,'Sonoma\nRiver',fontsize=fs)
ax1.text(562000,4228200,'Napa\nRiver',fontsize=fs)
ax1.text(544800,4178000,'Golden\nGate',fontsize=fs)
ax1.plot([546272,547400],[4184300,4182900],'k')
#ax1.text(572500,4135300,'Lower\nSouth\nBay',fontsize=fs)
ax1.text(570500,4139300,'Lower\nSouth\nBay',fontsize=fs)
ax1.text(581000,4156200,'Alameda\nCreek',fontsize=fs)



# lower south bay
fig2, ax2 = plt.subplots(figsize=(6.5,5.25), constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -10
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax2, column='bedelev', cmap=cmap, linewidth=ew1,  edgecolor=ec, 
    vmin=vmin, vmax=vmax)
ax2.axis(ax_southbay)
ax2.axis('off')
ax2.plot([587500,592500],[4153000,4153000],'k',linewidth=4)
ax2.text(590000,4153000+500,'5 km',fontsize=fs,ha='center',va='baseline')
for name in levee_dict_3.keys():
    x, y, z = levee_dict_3[name]
    ax2.plot(x, y, 'k', linewidth=0.5)
axins = ax2.inset_axes([0.05,0.1,0.3,0.02])
fig2.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
             cax=axins,
             shrink=0.5, aspect=50, orientation='horizontal')
axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
axins.set_xticks([-10,-5, 0, 5])
axins.set_xticklabels(['-10','-5','0','5'],fontsize=fs)

ax2.text(592000,4141190,'Guadalupe\nRiver',fontsize=fs)
ax2.text(593260,4146000,'Coyote\nCreek',fontsize=fs)

# palo alto potw (from .pli file)
#ax2.plot(578486.488321, 4146661.35511, 'k.')
ax2.text(578486.488321-150, 4146661.35511-150, 'Palo Alto\nWWTP',
    ha='right',va='top', fontsize=fs)
# sunnyvale
#ax2.plot(587111.724079, 4141950.38179, 'k.') 
ax2.text(587111.724079-150, 4141950.38179-150, 'Sunnyvale\nWWTP',
    ha='right',va='top', fontsize=fs) 
# san jose
#ax2.plot(592324.700567, 4143886.88362, 'k.')   
ax2.text(592324.700567+150, 4143886.88362-150, 'San Jose\nWWTP',
    ha='left',va='top', fontsize=fs)   

ax2.text(584380,4143830,'Guadalupe\nSlough',
    ha='right',va='top',fontsize=fs)
ax2.plot([584380,584930],[4143830,4144380],'k',linewidth=0.5)
ax2.text(588270,4144730,'Alviso\nSlough',
    ha='left',va='baseline',fontsize=fs)
ax2.text(587940,4150400,'Mowry\nSlough',
    ha='left',va='top',fontsize=fs)
ax2.text(582140,4154760,'Newark\nSlough',
    ha='left',va='top',fontsize=fs)


# list of pli files
bc_files = os.listdir(bc_path)
trib_files = [file for file in bc_files if ('flow.pli' in file) ]
source_files = os.listdir(source_path)
potw_files = [file for file in source_files if ('.pli' in file) ]

for itr, trib_file in enumerate(trib_files):

    df = pd.read_csv(os.path.join(bc_path,trib_file), 
         header=1, delim_whitespace=True, names=['x','y','label'])
    x = np.mean(df['x'].values)
    y = np.mean(df['y'].values)

    name = trib_file.split('_')[0]

    ax1.plot(x, y, 'mv', markersize=ms1, linewidth=LW)

    if is_point_inside(df['x'].iloc[0],df['y'].iloc[0], ax_southbay):
        ax2.plot(x, y, 'mv', markersize=ms2, linewidth=LW)


for ipo, potw_file in enumerate(potw_files):

    df = pd.read_csv(os.path.join(source_path,potw_file), 
         header=1, delim_whitespace=True, names=['x','y','label'])

    name = potw_file.split('.')[0]

    if len(df)==1:
        print('WARNING: %s only has one point' % potw_file)
        x = df.iloc[0]['x']
        y = df.iloc[0]['y']
    elif len(df)==2:
        x = df.iloc[1]['x']
        y = df.iloc[1]['y']

    ax1.plot(x, y, 'mo', markersize=ms1, linewidth=LW)
    if is_point_inside(x,y, ax_southbay):
        ax2.plot(x, y, 'mo', markersize=ms2, linewidth=LW)

fig1.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Labels_BCs.png'),dpi=600)
fig2.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Zoom_Labels_BCs.png'),dpi=600)




fig10, ax10 = plt.subplots(figsize=(6.5,4),constrained_layout=True)
cmap=cmocean.cm.deep_r
vmin = -30
vmax = 5
norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
gdf_grid.plot(ax=ax10, column='bedelev', cmap=cmap, edgecolor='k', linewidth=0.1, 
    vmin=vmin, vmax=vmax)
ax10.axis((565556.2196294932, 582528.19133571, 4148114.1666911887, 4159782.397239213))
ax10.axis('off')
fig10.savefig(os.path.join('maps','Map_Grid.png'),dpi=600)

if 1: # whole bay with inset but no labels, for ruth / will

    # whole bay
    fig1, ax1 = plt.subplots(figsize=(6.5,5), constrained_layout=True)
    cmap=cmocean.cm.deep_r
    vmin = -30
    vmax = 5
    norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
    gdf_grid.plot(ax=ax1, column='bedelev', cmap=cmap, linewidth=ew0, edgecolor=ec, 
        vmin=vmin, vmax=vmax)
    ax1.axis(ax_wholebay)
    ax1.axis('off')
    ax1.plot([500000,510000],[4220000,4220000],'k',linewidth=4)
    ax1.text(505000,4220000+2000,'10 km',fontsize=fs,ha='center',va='baseline')
    for name in levee_dict_3.keys():
        x, y, z = levee_dict_3[name]
        ax1.plot(x, y, 'k', linewidth=0.5)
    axins = ax1.inset_axes([0.65,0.6,0.3,0.02])
    fig1.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
                 cax=axins,
                 shrink=0.5, aspect=50, orientation='horizontal')
    axins.set_xlabel('bed elevation\n(meters above NAVD88)',fontsize=fs)
    axins.set_xticks([-30,-25,-20,-15,-10,-5,0,5])
    axins.set_xticklabels(['-30','-25','-20','-15','-10','-5','0','5'],fontsize=fs)

    axZ = (569484.14000373, 573535.7537627269, 4152250.1791397384, 4156748.662063331)
    widthIN = 0.3
    heightIN = widthIN * (axZ[3]-axZ[2])/(axZ[1]-axZ[0])
    axIN = (0.85, 0.10, widthIN, heightIN)

    axin1 = ax1.inset_axes(axIN)
    gdf_grid.plot(ax=axin1, column='bedelev', cmap=cmap, linewidth=ew1, edgecolor='k', 
        vmin=vmin, vmax=vmax)
    axin1.axis(axZ)
    axin1.axis('off')
    axin1.plot([axZ[0], axZ[1], axZ[1], axZ[0], axZ[0]], [axZ[2], axZ[2], axZ[3], axZ[3], axZ[2]], 'k')
    ax1.plot([axZ[0], axZ[1], axZ[1], axZ[0], axZ[0]], [axZ[2], axZ[2], axZ[3], axZ[3], axZ[2]], 'k', linewidth=0.5)

    fig1.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Labels_BCs_4Ruth.png'),dpi=600)
    fig1.savefig(os.path.join('maps','Map_Grid_and_Bathymetry_Labels_BCs_4Ruth_HIRES.png'),dpi=1200)
