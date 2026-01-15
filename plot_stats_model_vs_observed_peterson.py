import pandas as pd
import numpy as np
import xarray as xr
import matplotlib.pylab as plt
import matplotlib.dates as mdates
import seaborn as sns
from stompy import utils
import os, sys

cmap = sns.color_palette("rocket_r", as_cmap=True)
table_path = 'validation_stats'
plotdir = 'validation_plots'

# list of model runs
year_list = [2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022]
run_list = [
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2013-v24/runs/wy2013-v24/bc_files/', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2014-v24/runs/wy2014-v24/bc_files/', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2015-v24/runs/wy2015-v24/bc_files/', # /fortcollinsvol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2016-v24/runs/wy2016-v24/bc_files/', # /chicagovol2
    '/chicagovol2/hpcshared/open_bay/hydro/full_res/wy2017-v24/runs/wy2017-v24/bc_files/', # /chicagovol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2018-v24/runs/wy2018-v24/bc_files/', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2019-v24/runs/wy2019-v24/bc_files/', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2020-v24/runs/wy2020-v24/bc_files/', # /fortcollinsvol2
      '/boisevol2/hpcshared/open_bay/hydro/full_res/wy2021-v24/runs/wy2021-v24/bc_files/', # /boisevol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2022-v24/runs/wy2022-v24/bc_files/', # /fortcollinsvol2
'/fortcollinsvol2/hpcshared/open_bay/hydro/full_res/wy2023-v24/runs/wy2023-v24/bc_files/', # /fortcollinsvol2
]

# read jeresey and riovista flows directly from the model and interpolate
for iy in range(len(year_list)):
	df1 = pd.read_csv(os.path.join(run_list[iy], 'Jersey_flow_0001.tim'), names=['time','flow_cms'],delim_whitespace=True)
	df2 = pd.read_csv(os.path.join(run_list[iy], 'RioVista_flow_0001.tim'), names=['time','flow_cms'],delim_whitespace=True)
	df1['dt'] = np.datetime64('%d-08-01' % year_list[iy]) + df1['time'].astype('timedelta64[m]')
	df2['dt'] = np.datetime64('%d-08-01' % year_list[iy]) + df2['time'].astype('timedelta64[m]')
	ind1 = np.logical_and(df1['dt']>=np.datetime64('%d-10-01' % year_list[iy]), df1['dt']<np.datetime64('%d-10-01' % (year_list[iy]+1)))
	ind2 = np.logical_and(df2['dt']>=np.datetime64('%d-10-01' % year_list[iy]), df2['dt']<np.datetime64('%d-10-01' % (year_list[iy]+1)))
	
	if iy==0:
		time_jer = df1['dt'].loc[ind1].values
		flow_jer = df1['flow_cms'].loc[ind1].values
		time_rio = df2['dt'].loc[ind2].values
		flow_rio = df2['flow_cms'].loc[ind2].values
	else: 
		time_jer = np.concatenate([time_jer, df1['dt'].loc[ind1].values])
		flow_jer = np.concatenate([flow_jer, df1['flow_cms'].loc[ind1].values])
		time_rio = np.concatenate([time_rio, df2['dt'].loc[ind2].values])
		flow_rio = np.concatenate([flow_rio, df2['flow_cms'].loc[ind2].values])
time_del = np.arange(time_rio[0], time_rio[-1] + np.timedelta64(15,'m'), np.timedelta64(15,'m'))
flow_jer = np.interp((time_del-time_del[0])/np.timedelta64(1,'m'),
	                   (time_jer-time_jer[0])/np.timedelta64(1,'m'), flow_jer)
flow_rio = np.interp((time_del-time_del[0])/np.timedelta64(1,'m'),
	                   (time_rio-time_rio[0])/np.timedelta64(1,'m'), flow_rio)
flow_del = flow_rio + flow_jer

# hard code distance and station names from peterson cruise validation plots
dist_P=[  0. ,      1.6576  , 3.529  ,  6.8085  , 8.1507 , 10.6065 , 14.7543 , 17.564,
  20.2526,  23.5695,  26.1872,  28.756,   32.8382,  37.0911,  39.6557,  43.921,
  46.6266,  51.4501,  54.9481,  58.8909,  63.0794,  69.9895,  74.4288,  78.5444,
  84.4458,  89.7672,  93.5951,  96.7889,  99.7699, 104.981,  110.8977, 115.6252,
 119.8957, 125.3243, 127.7053, 132.9388]
st_names_P=['Calaveras Point', 'Mowry Slough', 'Newark Slough', 'Dumbarton Bridge', 'Ravenswood Point', 'Coyote Hills', 'Redwood Creek', 'Steinberger Slough', 'S. San Mateo Bridge', 'N. San Mateo Bridge', 'SF Airport', 'San Bruno Shoal', 'Oyster Point', 'Candlestick Point', "Hunter's Point", 'Potrero Point', 'Bay Bridge', 'Blossom Rock', 'Point Blunt', 'Racoon Strait', 'Charlie Buoy', 'Point San Pablo', 'Echo Buoy', 'N. Pinole Point', 'Pinole Shoal', 'Mare Island', 'Corckett', 'Benicia', 'Martinez', 'Avon Pier', 'Roe Island', 'Middle Ground', 'Simmons Point', 'Pittsburg', 'Chain Island', 'Sacramento River']


# read dayflow
dayflow_fn = os.path.join('observations','dayflow','dayflow-results-1997-2023.csv')
df = pd.read_csv(dayflow_fn)
date = pd.DatetimeIndex(df['Date']).values
OUT = df['OUT'].values * 0.0283168 # convert cfs to cms
ind = np.logical_and(date>=np.datetime64('2012-10-01'),
	                 date<=np.datetime64('2023-10-01'))
date=date[ind]
OUT = OUT[ind]

# read freshwater inflows
fresh = xr.open_dataset(os.path.join('observations','sfbay_potw_freshwater','sfbay_freshwater.nc'))
time_fresh = fresh.time.values
flow_fresh = fresh.flow_cms.values.sum(axis=0)
ind = np.logical_and(time_fresh>=np.datetime64('2012-10-01'),
	                 time_fresh<=np.datetime64('2023-10-01'))
time_fresh = time_fresh[ind]
flow_fresh = flow_fresh[ind]

# take a weekly average
time_flow = np.arange(np.datetime64('2012-10-04 12:00'),
	                  np.datetime64('2023-12-30'), np.timedelta64(7,'D'))
flow_fresh_1 = np.zeros(len(time_flow))
flow_delta_1 = np.zeros(len(time_flow))
flow_delta_2 = np.zeros(len(time_flow))

for it in range(len(time_flow)):
	ind = np.logical_and(date>=(time_flow[it]-np.timedelta64(84,'h')),
		                 date<=(time_flow[it]+np.timedelta64(84,'h')))
	flow_delta_1[it] = np.mean(OUT[ind])
	ind = np.logical_and(time_fresh>=(time_flow[it]-np.timedelta64(84,'h')),
		                 time_fresh<=(time_flow[it]+np.timedelta64(84,'h')))
	flow_fresh_1[it] = np.mean(flow_fresh[ind])
	ind = np.logical_and(time_del>=(time_flow[it]-np.timedelta64(84,'h')),
		                 time_del<=(time_flow[it]+np.timedelta64(84,'h')))
	flow_delta_2[it] = np.mean(flow_del[ind])
flow_delta_2[flow_delta_2<0] = 0

time_all = []
for year in np.arange(2013,2024):
	month_list = ['%d-10-01' % (year-1), '%d-11-01' % (year-1), '%d-12-01' % (year-1),
	             '%d-01-01' % year, '%d-02-01' % year, '%d-03-01' % year,
	             '%d-04-01' % year, '%d-05-01' % year, '%d-06-01' % year,
	             '%d-07-01' % year, '%d-08-01' % year, '%d-09-01' % year]
	for month in month_list:
		time_all.append(month)
time_all = np.array(time_all).astype('datetime64[D]')

for var_mod in ['salinity','temperature']:


	# load data from cruise and model
	outfile = os.path.join(table_path,'%s_profiles.npz' % var_mod)
	data = np.load(outfile, allow_pickle=True) #, time=time, dist=dist, omean=omean, ostrat=ostrat, mmean=mmean, mstrat=mstrat)
	time = data['time']
	dist1 = data['dist']
	omean1 = data['omean']
	mmean1 = data['mmean']
	ostrat1 = data['ostrat']
	mstrat1 = data['mstrat']

	# unique distances in order
	dist = np.unique(np.concatenate(dist1))

	# annoyingly, some of the cruises leave out one station
	# so we need to carefully recast the data onto a single
	# distance axis
	nd = len(dist)
	nt = len(time)
	omean = np.nan * np.ones((nt,nd))
	ostrat = np.nan * np.ones((nt,nd))
	mmean = np.nan * np.ones((nt,nd))
	mstrat = np.nan * np.ones((nt,nd))
	for it in range(nt):
		dist2 = dist1[it]
		for idist2 in range(len(dist2)):
			idist = dist==dist2[idist2]
			omean[it,idist] = omean1[it][idist2]
			ostrat[it,idist] = ostrat1[it][idist2]
			mmean[it,idist] = mmean1[it][idist2]
			mstrat[it,idist] = mstrat1[it][idist2]

	# compute number of stations in each transect
	nsta = np.sum(~np.isnan(omean),axis=1)
	
	# compute stats as a function of time
	mean_bias_t = np.nan*np.ones(nt)
	mean_skill_t = np.nan*np.ones(nt)
	mean_r2_t = np.nan*np.ones(nt)
	mean_ubrmse_t = np.nan*np.ones(nt)
	strat_bias_t = np.nan*np.ones(nt)
	strat_skill_t = np.nan*np.ones(nt)
	strat_r2_t = np.nan*np.ones(nt)
	strat_ubrmse_t = np.nan*np.ones(nt)
	for it in range(nt):
		if nsta[it]>=29:

			# depth average stats
			ind = ~np.isnan(omean[it,:]*mmean[it,:])
			mod_values = mmean[it,ind]
			obs_values = omean[it,ind]
			mean_bias_t[it]=np.mean(mod_values - obs_values)
			mean_skill_t[it]=utils.model_skill(mod_values,obs_values)
			mean_r2_t[it]=np.corrcoef(mod_values,obs_values)[0,1]
			mean_ubrmse_t[it] = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))
                    
			# strat stats
			ind = ~np.isnan(ostrat[it,:]*mstrat[it,:])
			mod_values = mstrat[it,ind]
			obs_values = ostrat[it,ind]
			strat_bias_t[it]=np.mean(mod_values - obs_values)
			strat_skill_t[it]=utils.model_skill(mod_values,obs_values)
			strat_r2_t[it]=np.corrcoef(mod_values,obs_values)[0,1]
			strat_ubrmse_t[it] = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))

	ms = 5
	color1='m'
	color2='k'
	color3='lightgrey'
	color4='darkgrey'

	fig, ax = plt.subplots(4,1,figsize=(6.5,6.5),constrained_layout=True)
	ax1=ax[0]
	ax1.plot(time,mean_bias_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(time,strat_bias_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	#ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	if var_mod=='salinity':
		ax1.set_ylim((-6,6))
		ax1.set_ylabel('bias (ppt)')
	else:
		ax1.set_ylim((-2.3,2.3))
		ax1.set_ylabel('bias ($^o$C)')
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$(cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)

	ax1=ax[1]
	ax1.plot(time,mean_ubrmse_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(time,strat_ubrmse_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	if var_mod=='salinity':
		ax1.set_ylim((0,4))
		ax1.set_ylabel('ubRMSE (ppt)')
	else:
		ax1.set_ylim((0,1.5))
		ax1.set_ylabel('ubRMSE ($^o$C)')
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$(cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)

	ax1=ax[2]
	ax1.plot(time,mean_r2_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(time,strat_r2_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	#ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	if var_mod=='salinity':
		ax1.set_ylim((0.8,1.05))
		ax1.set_yticks([0.85,0.9,0.95,1.0])
	else:
		ax1.set_ylim((0,1.05))
		ax1.set_yticks([0.10, 0.25, 0.40, 0.55, 0.7, 0.85, 1.0])
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$(cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)
	ax1.set_ylabel('r$^2$')


	ax1=ax[3]
	ax1.plot(time,mean_skill_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(time,strat_skill_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	#ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	if var_mod=='salinity':
		ax1.set_ylim((0.8,1.05))
		ax1.set_yticks([0.85,0.9,0.95,1.0])
	else:
		ax1.set_ylim((0,1.05))
		ax1.set_yticks([0.10, 0.25, 0.40, 0.55, 0.7, 0.85, 1.0])
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$(cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)
	ax1.set_ylabel('skill')

	fig.savefig(os.path.join('validation_plots','%s_transects' % var_mod,'cruise_%s_stats_vs_time_4paper.png' % var_mod),dpi=300)

	# PLOT THE STATS VS TIME AGAIN, BUT JUST THE BIAS AND RMSE, AND FORMAT FOR PAPER

	ms = 3
	color1='m'
	color2='k'
	color3='lightgrey'
	color4='darkgrey'

	fig, ax = plt.subplots(2,1,figsize=(6.5,4),constrained_layout=True)
	ax1=ax[0]
	ax1.plot(time,mean_bias_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(time,strat_bias_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	#ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	if var_mod=='salinity':
		ax1.set_ylim((-6,6))
		ax1.set_ylabel('bias (ppt)')
	else:
		ax1.set_ylim((-2.3,2.3))
		ax1.set_ylabel('bias ($^o$C)')
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$(cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)

	ax1=ax[1]
	ax1.plot(time,mean_ubrmse_t,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(time,strat_ubrmse_t,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.legend()
	ax1.grid()
	ax1.set_xlim((np.datetime64('2012-10-01'),
		          np.datetime64('2023-10-01')))
	if var_mod=='salinity':
		ax1.set_ylim((0,5))
		ax1.set_ylabel('ubRMSE (ppt)')
	else:
		ax1.set_ylim((0,1.5))
		ax1.set_ylabel('ubRMSE ($^o$C)')
	ax1.xaxis.set_major_locator(mdates.YearLocator()) 
	ax2 = ax1.twinx()
	ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	ax1.patch.set_visible(False) # hide the 'canvas'
	ax2.stackplot(time_flow,[flow_delta_2/1000,flow_fresh_1/1000],colors=[color3,color4])
	ax2.set_ylabel('Inflow x 10$^{-3}$ (cms)',color=color4)
	ax2.tick_params(axis='y', labelcolor=color4)

	fig.savefig(os.path.join('validation_plots','%s_transects' % var_mod,'cruise_%s_stats_vs_time.png' % var_mod),dpi=300)

	##### END FORMATTED FOR PAPER


	# compute stats as a function of distance

	# first find the times that have 29 or more stations
	nsta = np.sum(~np.isnan(omean),axis=1)
	jnd = nsta>=29
	omean1 = omean[jnd,:]
	mmean1 = mmean[jnd,:]
	ostrat1 = ostrat[jnd,:]
	mstrat1 = mstrat[jnd,:]

	# now find the stations with between 87 and 91 points in time
	ntim = np.sum(~np.isnan(omean1), axis=0)
	jnd = ntim>=87
	omean1 = omean1[:,jnd]
	mmean1 = mmean1[:,jnd]
	ostrat1 = ostrat1[:,jnd]
	mstrat1 = mstrat1[:,jnd]
	dist = dist[jnd]
	nd = len(dist)

	npts_d = np.nan*np.ones(nd)
	mean_bias_d = np.nan*np.ones(nd)
	mean_skill_d = np.nan*np.ones(nd)
	mean_r2_d = np.nan*np.ones(nd)
	mean_ubrmse_d = np.nan*np.ones(nd)
	strat_bias_d = np.nan*np.ones(nd)
	strat_skill_d = np.nan*np.ones(nd)
	strat_r2_d = np.nan*np.ones(nd)
	strat_ubrmse_d = np.nan*np.ones(nd)
	for iid in range(nd):

		# depth average stats
		ind = ~np.isnan(omean1[:,iid]*mmean1[:,iid])
		mod_values = mmean1[ind,iid]
		obs_values = omean1[ind,iid]
		mean_bias_d[iid]=np.mean(mod_values - obs_values)
		mean_skill_d[iid]=utils.model_skill(mod_values,obs_values)
		mean_r2_d[iid]=np.corrcoef(mod_values,obs_values)[0,1]
		mean_ubrmse_d[iid] = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))
		npts_d[iid] = np.sum(ind)

        # strat stats
		ind = ~np.isnan(ostrat1[:,iid]*mstrat1[:,iid])
		mod_values = mstrat1[ind,iid]
		obs_values = ostrat1[ind,iid]
		strat_bias_d[iid]=np.mean(mod_values - obs_values)
		strat_skill_d[iid]=utils.model_skill(mod_values,obs_values)
		strat_r2_d[iid]=np.corrcoef(mod_values,obs_values)[0,1]
		strat_ubrmse_d[iid] = utils.rms((mod_values-np.mean(mod_values)) - (obs_values-np.mean(obs_values)))

	ms = 5
	color1='m'
	color2='k'
	color3='gold'

	fig, ax = plt.subplots(4,1,figsize=(6.5,8),constrained_layout=True)

	ax1=ax[0]
	ax1.plot(dist,mean_bias_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(dist,strat_bias_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((-3,3))
		ax1.set_ylabel('bias (ppt)')
	else:
		ax1.set_ylim((-0.6,0.6))
		ax1.set_ylabel('bias ($^o$C)')
	#ax2 = ax1.twinx()
	#ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	#ax1.patch.set_visible(False) # hide the 'canvas'
	#ax2.plot(dist,npts_d,'s',color=color3,fillstyle=None,markersize=ms)
	#ax2.set_ylim((0,250))
	#ax2.set_ylabel('number of points')

	ax1=ax[1]
	ax1.plot(dist,mean_ubrmse_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(dist,strat_ubrmse_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.legend(loc='upper right')
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((0,4))
		ax1.set_ylabel('ubRMSE (ppt)')
	else:
		ax1.set_ylim((0,1))
		ax1.set_ylabel('ubRMSE ($^o$C)')
	#ax2 = ax1.twinx()
	#ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	#ax1.patch.set_visible(False) # hide the 'canvas'
	#ax2.plot(dist,npts_d,'s',label='number of points',color=color3,fillstyle=None,markersize=ms)
	#ax2.set_ylim((0,250))
	#ax2.set_ylabel('number of points')
	#ax2.legend(loc='lower right')

	ax1=ax[2]
	ax1.plot(dist,mean_r2_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(dist,strat_r2_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	ax1.set_ylim((0,1.05))
	#ax2 = ax1.twinx()
	#ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	#ax1.patch.set_visible(False) # hide the 'canvas'
	#ax2.plot(dist,npts_d,'s',color=color3,fillstyle=None,markersize=ms)
	#ax2.set_ylim((0,250))
	#ax2.set_ylabel('number of points')
	ax1.set_ylabel('r$^2$')


	ax1=ax[3]
	ax1.plot(dist,mean_skill_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	ax1.plot(dist,strat_skill_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	ax1.set_ylim((0,1.05))
	#ax2 = ax1.twinx()
	#ax1.set_zorder(ax2.get_zorder()+1) # put ax in front of ax2
	#ax1.patch.set_visible(False) # hide the 'canvas'
	#ax2.plot(dist,npts_d,'s',color=color3,fillstyle=None,markersize=ms)
	#ax2.set_ylim((0,250))
	#ax2.set_ylabel('number of points')
	ax1.set_ylabel('skill')
	ax1.set_xlabel('Distance from Station 36 (km)')

	fig.savefig(os.path.join('validation_plots','%s_transects' % var_mod,'cruise_%s_stats_vs_dist.png' % var_mod),dpi=300)

##### now stats vs distance for paper


	fig, ax = plt.subplots(4,1,figsize=(6.5,8.5),constrained_layout=True)

	ax1=ax[0]
	ax1.plot(dist,mean_bias_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(dist,strat_bias_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	#ax1.legend(loc='upper right')
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((-3.2,3.2))
		ax1.set_ylabel('bias (ppt)')
	else:
		ax1.set_ylim((-0.6,0.6))
		ax1.set_ylabel('bias ($^o$C)')
	ax1.set_xticks(dist_P[::3])
	ax1.set_xticklabels([])

	ax1=ax[1]
	ax1.plot(dist,mean_ubrmse_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(dist,strat_ubrmse_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((0,3.2))
		ax1.set_ylabel('ubRMSE (ppt)')
	else:
		ax1.set_ylim((0,1))
		ax1.set_ylabel('ubRMSE ($^o$C)')
	ax1.set_xticks(dist_P[::3])
	ax1.set_xticklabels([])

	ax1=ax[2]
	ax1.plot(dist,mean_r2_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(dist,strat_r2_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((0.6,1.05))
		ax1.set_yticks([0.65,0.7,0.75,0.8,0.85,0.9,0.95,1.0])
	else:
		ax1.set_ylim((0.8,1.05))
		ax1.set_yticks([0.85,0.9,0.95,1.0])
	ax1.set_ylabel('r$^2$')
	ax1.set_xticks(dist_P[::3])
	ax1.set_xticklabels([])

	ax1=ax[3]
	ax1.plot(dist,mean_skill_d,'o',label='depth average',color=color1,fillstyle=None,markersize=ms)
	#ax1.plot(dist,strat_skill_d,'d',label='max minus min',color=color2,fillstyle=None,markersize=ms)
	ax1.grid()
	ax1.set_xlim((-1,np.max(dist)+1))
	if var_mod=='salinity':
		ax1.set_ylim((0.6,1.05))
		ax1.set_yticks([0.65,0.7,0.75,0.8,0.85,0.9,0.95,1.0])
	else:
		ax1.set_ylim((0.8,1.05))
		ax1.set_yticks([0.85,0.9,0.95,1.0])
	ax1.set_ylabel('skill')
	ax1.set_xticks(dist_P[::3])
	ax1.set_xticklabels(st_names_P[::3], rotation=45,ha='right')

	fig.savefig(os.path.join('validation_plots','%s_transects' % var_mod,'cruise_%s_stats_vs_dist_4paper.png' % var_mod),dpi=300)


##############



	# # now plot everything
	# dg,tg = np.meshgrid(dist,time)

	# vmax = np.max([np.nanmax(mmean),np.nanmax(omean)])
	# vmax_diff = np.nanmax(np.abs(mmean-omean))

	# fig, ax = plt.subplots(1,3, figsize=(6.5,8), constrained_layout=True)
	# im1 = ax[0].pcolor(dg, tg, omean,cmap=cmap, vmin=0, vmax=vmax)
	# im2 = ax[1].pcolor(dg, tg, mmean,cmap=cmap, vmin=0, vmax=vmax)
	# im3 = ax[2].pcolor(dg, tg, mmean-omean,cmap=cmap, vmin=-vmax_diff, vmax=vmax_diff)
	# for ax1 in ax:
	# 	ax1.set_xlabel('Distance from\nStation 36 (km)')
	# 	yticks = (np.datetime64('1970-01-01')+
	# 		      ax1.get_yticks().astype('timedelta64[D]')).astype('datetime64[Y]')
	# 	ax1.set_yticklabels(yticks, rotation = 270)
	# fig.colorbar(im1, ax=ax[0], orientation='horizontal', label='Observed')
	# fig.colorbar(im2, ax=ax[1], orientation='horizontal', label='Modeled')
	# fig.colorbar(im3, ax=ax[2], orientation='horizontal', label='Modeled')

	# fig.savefig(os.path.join('validation_plots','%s_transects' % var_mod,'cruise_%s_compare_all.png' % var_mod),dpi=300)


