import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import seaborn as sns
import os, sys

cmap = sns.color_palette("rocket_r", as_cmap=True)
table_path = 'validation_stats'
plotdir = 'validation_plots'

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

	# for plotting, let's do it at a monthly time step, picking the
	# dataset with the most stations within that month to represent
	nt = len(time_all)
	omean_all = np.nan * np.ones((nt,nd))
	ostrat_all = np.nan * np.ones((nt,nd))
	mmean_all = np.nan * np.ones((nt,nd))
	mstrat_all = np.nan * np.ones((nt,nd))

	for it in range(nt):

		if it<(nt-1):
			ind = np.logical_and(time>=time_all[it], time< time_all[it+1])
		else:
			ind = time>=time_all[it]

		if np.sum(ind)==0:
			continue
		elif np.sum(ind)==1:
			omean_all[it,:] = omean[ind,:]
			ostrat_all[it,:] = ostrat[ind,:]
			mmean_all[it,:] = mmean[ind,:]
			mstrat_all[it,:] = mstrat[ind,:]
		else:
			nsta = np.sum(~np.isnan(omean[ind,:]),axis=1)
			jnd = np.argmax(nsta==np.max(nsta))
			omean_all[it,:] = omean[ind,:][jnd,:]
			ostrat_all[it,:] = ostrat[ind,:][jnd,:]
			mmean_all[it,:] = mmean[ind,:][jnd,:]
			mstrat_all[it,:] = mstrat[ind,:][jnd,:]

	# get rid of the second to last point cuz it puts a big empty bar across 
	# both model and observed data
	ind = ~(dist==dist[-2])
	dist = dist[ind]
	omean_all = omean_all[:,ind]
	ostrat_all = ostrat_all[:,ind]
	mmean_all = mmean_all[:,ind]
	mstrat_all = mstrat_all[:,ind]

	# now plot depth average

	if var_mod=='salinity':

		vmax_mean = np.nanpercentile(omean_all, 97.5)
		vmax_diff = np.nanpercentile(np.abs(mmean_all-omean_all),95)

		fig, ax = plt.subplots(1,3, figsize=(6.5,8), constrained_layout=True)
		im1 = ax[0].pcolor(dist, time_all, omean_all,cmap=cmap, vmin=0, vmax=vmax_mean)
		im2 = ax[1].pcolor(dist, time_all, mmean_all,cmap=cmap, vmin=0, vmax=vmax_mean)
		im3 = ax[2].pcolor(dist, time_all, mmean_all-omean_all,cmap=cmap, vmin=-vmax_diff, vmax=vmax_diff)
		for ax1 in ax:
			ax1.set_xlabel('Distance from\nStation 36 (km)')
			yticks = (np.datetime64('1970-01-01')+
				      ax1.get_yticks().astype('timedelta64[D]')).astype('datetime64[Y]')
			ax1.set_yticklabels(yticks, rotation = 270)
		fig.colorbar(im1, ax=ax[0], orientation='horizontal', label='Observed Depth Avg.\nSalinty (PSU)')
		fig.colorbar(im2, ax=ax[1], orientation='horizontal', label='Modeled Depth Avg.\nSalinty (PSU)')
		fig.colorbar(im3, ax=ax[2], orientation='horizontal', label='Modeled - Observed (PSU)')
	
	elif var_mod=='temperature':

		vmin_mean = np.nanpercentile(omean_all, 2.5)
		vmax_mean = np.nanpercentile(omean_all, 97.5)
		vmax_diff = np.nanpercentile(np.abs(mmean_all-omean_all),95)

		fig, ax = plt.subplots(1,3, figsize=(6.5,8), constrained_layout=True)
		im1 = ax[0].pcolor(dist, time_all, omean_all,cmap=cmap, vmin=vmin_mean, vmax=vmax_mean)
		im2 = ax[1].pcolor(dist, time_all, mmean_all,cmap=cmap, vmin=vmin_mean, vmax=vmax_mean)
		im3 = ax[2].pcolor(dist, time_all, mmean_all-omean_all,cmap=cmap, vmin=-vmax_diff, vmax=vmax_diff)
		for ax1 in ax:
			ax1.set_xlabel('Distance from\nStation 36 (km)')
			yticks = (np.datetime64('1970-01-01')+
				      ax1.get_yticks().astype('timedelta64[D]')).astype('datetime64[Y]')
			ax1.set_yticklabels(yticks, rotation = 270)
		fig.colorbar(im1, ax=ax[0], orientation='horizontal', label='Observed Depth Avg.\nTemp. ($^o$C)')
		fig.colorbar(im2, ax=ax[1], orientation='horizontal', label='Modeled Depth Avg.\nTemp. ($^o$C)')
		fig.colorbar(im3, ax=ax[2], orientation='horizontal', label='Modeled - Observed ($^o$C)')
	

	fig.savefig(os.path.join(plotdir,'Peterson_Mod_vs_Obs_Mean_%s.png' % var_mod))
	plt.close('all')

	# next plot stratification (max minus min)

	if var_mod=='salinity':

		vmax_strat = np.nanpercentile(ostrat_all, 97.5)
		vmax_diff = np.nanpercentile(np.abs(mstrat_all-ostrat_all),95)		

		fig, ax = plt.subplots(1,3, figsize=(6.5,8), constrained_layout=True)
		im1 = ax[0].pcolor(dist, time_all, ostrat_all,cmap=cmap, vmin=0, vmax=vmax_strat)
		im2 = ax[1].pcolor(dist, time_all, mstrat_all,cmap=cmap, vmin=0, vmax=vmax_strat)
		im3 = ax[2].pcolor(dist, time_all, mstrat_all-ostrat_all,cmap=cmap, vmin=-vmax_diff, vmax=vmax_diff)
		for ax1 in ax:
			ax1.set_xlabel('Distance from\nStation 36 (km)')
			yticks = (np.datetime64('1970-01-01')+
				      ax1.get_yticks().astype('timedelta64[D]')).astype('datetime64[Y]')
			ax1.set_yticklabels(yticks, rotation = 270)
		fig.colorbar(im1, ax=ax[0], orientation='horizontal', label='Observed Salinty\nStratification (PSU)')
		fig.colorbar(im2, ax=ax[1], orientation='horizontal', label='Modeled Salinty\nStratification (PSU)')
		fig.colorbar(im3, ax=ax[2], orientation='horizontal', label='Modeled - Observed (PSU)')
	
	elif var_mod=='temperature':

		vmax_strat = np.nanpercentile(ostrat_all, 97.5)
		vmax_diff = np.nanpercentile(np.abs(mstrat_all-ostrat_all),95)	

		fig, ax = plt.subplots(1,3, figsize=(6.5,8), constrained_layout=True)
		im1 = ax[0].pcolor(dist, time_all, ostrat_all,cmap=cmap, vmin=0, vmax=vmax_strat)
		im2 = ax[1].pcolor(dist, time_all, mstrat_all,cmap=cmap, vmin=0, vmax=vmax_strat)
		im3 = ax[2].pcolor(dist, time_all, mstrat_all-ostrat_all,cmap=cmap, vmin=-vmax_diff, vmax=vmax_diff)
		for ax1 in ax:
			ax1.set_xlabel('Distance from\nStation 36 (km)')
			yticks = (np.datetime64('1970-01-01')+
				      ax1.get_yticks().astype('timedelta64[D]')).astype('datetime64[Y]')
			ax1.set_yticklabels(yticks, rotation = 270)
		fig.colorbar(im1, ax=ax[0], orientation='horizontal', label='Observed Temperature\nStratification ($^o$C)')
		fig.colorbar(im2, ax=ax[1], orientation='horizontal', label='Modeled Temperature\nStratification ($^o$C)')
		fig.colorbar(im3, ax=ax[2], orientation='horizontal', label='Modeled - Observed ($^o$C)')

	fig.savefig(os.path.join(plotdir,'Peterson_Mod_vs_Obs_Strat_%s.png' % var_mod))
	plt.close('all')