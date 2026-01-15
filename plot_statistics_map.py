import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import xarray as xr
import geopandas as gpd
from shapely.geometry import Polygon
import utm
import seaborn as sns
import os, sys
import matplotlib.colors as colors
from matplotlib.gridspec import GridSpec
from matplotlib import colormaps
from matplotlib.colors import ListedColormap

cmap = sns.color_palette("rocket_r", as_cmap=True)

cmap_discrete_3 = colors.ListedColormap(['lightcyan','chartreuse','hotpink'])
cmap_discrete_4 = colors.ListedColormap(['lightcyan','chartreuse','hotpink','darkviolet'])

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

###################################################
# VELOCITY
###################################################

# adcp statistics
df = pd.read_csv(os.path.join('validation_stats','adcp_principal_validation.csv'))
x_list = []
y_list = []
amplitude_list = []
lag_list = []
station_list = []
theta_mod_list = []
theta_obs_list = []
skill_list = []
target_list = []
for i in range(len(df)):
	station = df.iloc[i]['Station']
	amplitude = df.iloc[i]['Amplitude']
	lag = df.iloc[i]['Lag (min)']
	theta_mod = df.iloc[i]['theta_mod']
	theta_obs = df.iloc[i]['theta_obs']
	skill = df.iloc[i]['Skill']
	target = df.iloc[i]['RMSE']/df.iloc[i]['St. Dev. Observed']
	# open data file to get coordinates
	try:
		dat = xr.open_dataset(os.path.join('observations','noaa_adcp',station[:7] + '-2012.nc'))
	except:
		dat = xr.open_dataset(os.path.join('observations','noaa_adcp',station[:7] + '-2013.nc'))
	x, y, dum1, dum2 = utm.from_latlon(dat.latitude.values,dat.longitude.values)
	x_list.append(x)
	y_list.append(y)
	amplitude_list.append(amplitude)
	lag_list.append(lag)
	station_list.append(station[:7])
	theta_mod_list.append(theta_mod)
	theta_obs_list.append(theta_obs)
	skill_list.append(skill)
	target_list.append(target)

# plot
fig, ax = plt.subplots(2,1, figsize=(6,8), constrained_layout=True)
for ax1 in ax:
	gdf_outer.plot(ax=ax1, color='lightgray')
	ax1.axis('off')
	ax1.axis((523190.4938086846, 611734.082658019, 4148199.656027403, 4220033.283423609))
sc0 = ax[0].scatter(x_list, y_list, c=amplitude_list, vmin=0, vmax=2, cmap=cmap)
fig.colorbar(sc0, ax=ax[0], label='Amplification: $\sigma_m/\sigma_o$')
sc1 = ax[1].scatter(x_list, y_list, c=lag_list, vmin=-120, vmax=120, cmap=cmap)
fig.colorbar(sc1, ax=ax[1], label='Lag (min)')
fig.savefig(os.path.join('validation_plots','Velocity_Map_Amplitude_Lag.png'), dpi=300)

# plot
fig, ax = plt.subplots(2,1, figsize=(6,8), constrained_layout=True)
for ax1 in ax:
	gdf_outer.plot(ax=ax1, color='lightgray')
	ax1.axis('off')
	ax1.axis((523190.4938086846, 611734.082658019, 4148199.656027403, 4220033.283423609))
sc0 = ax[0].scatter(x_list, y_list, c=amplitude_list, vmin=0, vmax=2, cmap='jet')
fig.colorbar(sc0, ax=ax[0], label='Amplification: $\sigma_m/\sigma_o$')
sc1 = ax[1].scatter(x_list, y_list, c=lag_list, vmin=-120, vmax=120, cmap='jet')
fig.colorbar(sc1, ax=ax[1], label='Lag (min)')
fig.savefig(os.path.join('validation_plots','Velocity_Map_Amplitude_Lag_JET.png'), dpi=300)

#########################################
# now plot velocity maps with numbers instead of colors for amplitudes and lags
########################################

plt.close('all')

st_dict = { #(dx, dy, ha, va)
 'SFB1301' : (1000,0,'left','baseline'),
 'SFB1302' : (1000,0,'left','baseline'),
 'SFB1304' : (1000,-500,'left','top'), #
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
 'SFB1310' : (1000,-250,'left','center'), #
 'SFB1311' : (1000,0,'left','baseline'),
 'SFB1312' : (1000,0,'left','baseline'),
 'SFB1201' : (1000,-500,'left','baseline'),
 'SFB1220' : (1000,0,'left','top'), #
 'SFB1221' : (1000,0,'left','baseline'),
 'SFB1222' : (1000,0,'left','baseline'),
 'SFB1223' : (1000,0,'left','baseline'),
 'SFB1313' : (-1000,0,'right','baseline'), #
 'SFB1314' : (1000,-1000,'left','top'),
 'SFB1315' : (1000,-1000,'left','top'),
 'SFB1316' : (-1000,0,'right','baseline'),
 'SFB1317' : (-1000,0,'right','baseline'),
 'SFB1318' : (0,2250,'left','baseline'),
 'SFB1319' : (1000,750,'left','baseline'),
 'SFB1320' : (1000,-1000,'left','top'),
 'SFB1322' : (1000,0,'left','baseline'),
 'SFB1323' : (0,1000,'right','baseline'),
 'SFB1324' : (-1000,0,'right','top'),
 'SFB1325' : (0,-1000,'right','top'),
 'SFB1326' : (500,500,'left','baseline'),
 'SFB1327' : (0,-1000,'right','top'),
 'SFB1328' : (0,-1000,'left','top'),
 'SFB1329' : (1000,1000,'left','baseline'),
 'SFB1330' : (-1000,0,'right','baseline'),
 'SFB1331' : (1000,0,'left','center'),
 'SFB1332' : (1000,0,'left','baseline')}

fig, ax = plt.subplots(2,1, figsize=(6.5,8.5), constrained_layout=True)
for ax1 in ax:
	gdf_outer.plot(ax=ax1, color='lightgray')
	ax1.axis('off')
	ax1.axis((523190.4938086846, 611734.082658019, 4148199.656027403, 4220033.283423609))
sc0 = ax[0].scatter(x_list, y_list, c=amplitude_list, vmin=0, vmax=2, cmap=cmap)
fig.colorbar(sc0, ax=ax[0], label='Amplification: $\sigma_m/\sigma_o$')
sc1 = ax[1].scatter(x_list, y_list, c=lag_list, vmin=-120, vmax=120, cmap=cmap)
fig.colorbar(sc1, ax=ax[1], label='Lag (min)')
for i in range(len(amplitude_list)):
	dx, dy, ha, va = st_dict[station_list[i]]
	#ax[0].plot(x_list[i],y_list[i],'k.')
	ax[0].text(x_list[i]+dx, y_list[i]+dy, '%0.2f' % amplitude_list[i], ha=ha, va=va, fontsize=8)

	#ax[1].plot(x_list[i],y_list[i],'k.')
	ax[1].text(x_list[i]+dx, y_list[i]+dy, '%0.0f' % lag_list[i], ha=ha, va=va, fontsize=8)
fig.savefig(os.path.join('validation_plots','Velocity_Map_Amplitude_Lag_NUMBER.png'), dpi=300)






#############################################
# velocity direction, amplitude, and lag...
#############################################


st_dict = { #(dx, dy, ha, va)
 'SFB1301' : (1000,0,'left','baseline'),
 'SFB1302' : (1000,0,'left','baseline'),
 'SFB1304' : (-1000,-500,'right','top'), #
 'SFB1305' : (1000,0,'left','baseline'),
 'SFB1306' : (1500,-1000,'left','baseline'),
 'SFB1307' : (1000,0,'left','baseline'),
 'SFB1308' : (1000,0,'left','baseline'),
 'SFB1202' : (1000,0,'left','baseline'),
 'SFB1215' : (1000,0,'left','baseline'),
 'SFB1216' : (1000,-1000,'left','baseline'),
 'SFB1217' : (1000,0,'left','baseline'),
 'SFB1218' : (1000,0,'left','baseline'),
 'SFB1219' : (1000,0,'left','baseline'),
 'SFB1309' : (1000,0,'left','baseline'),
 'SFB1310' : (-1000,-250,'right','center'), #
 'SFB1311' : (1000,0,'left','baseline'),
 'SFB1312' : (1000,0,'left','baseline'),
 'SFB1201' : (1000,-1500,'left','baseline'),
 'SFB1220' : (1000,-1000,'left','top'), #
 'SFB1221' : (250,1250,'left','baseline'),
 'SFB1222' : (1000,0,'left','baseline'),
 'SFB1223' : (1000,0,'left','baseline'),
 'SFB1313' : (-1000,0,'right','baseline'), #
 'SFB1314' : (1000,-1000,'left','top'),
 'SFB1315' : (1000,0,'left','top'),
 'SFB1316' : (-1000,0,'right','baseline'),
 'SFB1317' : (-1000,1000,'right','baseline'),
 'SFB1318' : (-1000,3250,'left','baseline'),
 'SFB1319' : (1000,750,'left','baseline'),
 'SFB1320' : (1000,-1000,'left','top'),
 'SFB1322' : (1000,0,'left','baseline'),
 'SFB1323' : (0,750,'right','baseline'),
 'SFB1324' : (-1250,0,'right','top'),
 'SFB1325' : (0,-1000,'right','top'),
 'SFB1326' : (250,-2000,'right','top'),
 'SFB1327' : (0,-1000,'center','top'),
 'SFB1328' : (750,-1000,'left','top'),
 'SFB1329' : (1000,500,'left','baseline'),
 'SFB1330' : (-1000,0,'right','baseline'),
 'SFB1331' : (0,1000,'center','baseline'),
 'SFB1332' : (1000,0,'left','baseline')}

titlefont = 8

fig = plt.figure(figsize=(6.5,6.5), constrained_layout=True)
gs = GridSpec(2, 4, figure=fig)
ax0 = fig.add_subplot(gs[0,1:3])
ax1 = fig.add_subplot(gs[1,0:2])
ax2 = fig.add_subplot(gs[1,2:4])
for ax in [ax0,ax1,ax2]:
	gdf_outer.plot(ax=ax, color='lightgray')
	ax.axis('off')
	ax.axis((523190.4938086846, 611734.082658019, 4146199.656027403, 4221033.283423609))
	#ax.axis((523190.4938086846, 611734.082658019, 4148199.656027403, 4220033.283423609))
	#ax.axis((523190.4938086846, 611734.082658019, 4134370.722411021, 4236807.203694713))#4148199.656027403, 4220033.283423609))

# add a pair of arrows to indicate the positive velocity direction
length=3000
for i in range(len(x_list)):
	theta_obs = theta_obs_list[i]
	theta_mod = theta_mod_list[i]
	xy = [x_list[i], y_list[i]]
	for a_theta,col,width in [(theta_obs,'k',200),(theta_mod,'m',200)]:

		head_width=10*width
		head_length = head_width

	    # Add an arrow: plt.arrow(x_start, y_start, dx, dy, **kwargs)
		# Starts at (2, 4), extends 2 units in x and 2 units in y
		ax0.arrow(xy[0], xy[1], length*np.cos(a_theta), length*np.sin(a_theta), fc=col, ec=col, width=width,
			head_width=head_width, head_length=head_length)
ax0.set_title('velocity direction\nobserved = black, modeled = magenta', fontsize=titlefont)

text_size = 8
ax1.plot(x_list, y_list, 'k.')
ax2.plot(x_list, y_list, 'k.')
for i in range(len(amplitude_list)):
	dx, dy, ha, va = st_dict[station_list[i]]
	#ax[0].plot(x_list[i],y_list[i],'k.')
	ax1.text(x_list[i]+dx, y_list[i]+dy, '%0.2f' % amplitude_list[i], ha=ha, va=va, fontsize=text_size)

	#ax[1].plot(x_list[i],y_list[i],'k.')
	ax2.text(x_list[i]+dx, y_list[i]+dy, '%0.0f' % lag_list[i], ha=ha, va=va, fontsize=text_size)

ax1.set_title('amplification factor ($\sigma_m/\sigma_o$)', fontsize=titlefont)
ax2.set_title('model lag (minutes)', fontsize=titlefont)


ax0.text(0.95, 0.05, '(a)',
            transform=ax0.transAxes, size=10, 
            verticalalignment='bottom', horizontalalignment='right')
ax1.text(0.95, 0.05, '(b)',
            transform=ax1.transAxes, size=10, 
            verticalalignment='bottom', horizontalalignment='right')
ax2.text(0.95, 0.05, '(c)',
            transform=ax2.transAxes, size=10, 
            verticalalignment='bottom', horizontalalignment='right')


fig.savefig(os.path.join('validation_plots','Velocity_Map_Direction_Amplitude_Lag_NUMBER.png'), dpi=300)




##########################################
# velocity skill and target accuracy
##########################################

target_list = np.array(target_list)
skill_list = np.array(skill_list)

skill_rating = np.ones(len(skill_list))
target_rating = np.ones(len(target_list))

skill_rating[skill_list>0.9] = 3
skill_rating[np.logical_and(skill_list>0.8, skill_list<=0.9)] = 2
skill_rating[skill_list<=0.8] = 1

target_rating[target_list<0.25] = 4
target_rating[np.logical_and(target_list>=0.25,target_list<0.5)] = 3
target_rating[np.logical_and(target_list>=0.5,target_list<1)] = 2
target_rating[target_list>1.0] = 1

plt.close('all')


cmap = colormaps['plasma']
cmap_4 = cmap(np.linspace(0, 1, 4))
cmap_3 = cmap_4[0:3]
size = 50
ec = 'k'
lw = 0.2


fig, ax = plt.subplots(1,2, figsize=(6.5,3.5), constrained_layout=True)#, facecolor='lightgray')
for ax1 in ax:
	gdf_outer.plot(ax=ax1, color='lightgrey')
	ax1.axis('off')
	ax1.axis((523190.4938086846, 611734.082658019, 4148199.656027403, 4220033.283423609))
sc0 = ax[0].scatter(x_list, y_list, c=skill_rating, s=size, vmin=0.5, vmax=3.5, 
	edgecolors=ec,linewidths=lw,cmap=ListedColormap(cmap_3))

cbar0 = fig.colorbar(sc0, ax=ax[0], label='Skill Accuracy', orientation='horizontal', ticks=[1,2,3])
cbar0.ax.set_xticklabels(['Poor\nAgreement','Acceptable','Accurate'])


sc1 = ax[1].scatter(x_list, y_list, c=target_rating, s=size, vmin=0.5, vmax=4.5, 
	edgecolors=ec,linewidths=lw,cmap=ListedColormap(cmap_4))
cbar1=fig.colorbar(sc1, ax=ax[1], label='Target Accuracy', orientation='horizontal', ticks=[1,2,3,4])
cbar1.ax.set_xticklabels(['Poor\nAgreement','Acceptable','Accurate','Very\nAccurate'])

ax[0].text(0.95, 0.05, '(a)',
            transform=ax[0].transAxes, size=10, 
            verticalalignment='bottom', horizontalalignment='right')
ax[1].text(0.95, 0.05, '(b)',
            transform=ax[1].transAxes, size=10, 
            verticalalignment='bottom', horizontalalignment='right')




fig.savefig(os.path.join('validation_plots','Velocity_Map_Skill_Target_Accuracy.png'), dpi=300)
