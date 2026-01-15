import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import os, sys
import matplotlib.dates as mdates

plotdir = 'validation_plots'

for method in [1,2]:

	df1 = pd.read_csv(os.path.join('validation_stats','salinity_transects_mean.csv'))
	df2 = pd.read_csv(os.path.join('validation_stats','temperature_transects_mean.csv'))
	
	df3 = pd.read_csv(os.path.join('validation_stats','salinity_transects_diff.csv'))
	df4 = pd.read_csv(os.path.join('validation_stats','temperature_transects_diff.csv'))
	
	ind1 = df1['Num. Stations'].values >= 29
	ind2 = df2['Num. Stations'].values >= 29
	ind3 = df3['Num. Stations'].values >= 29
	ind4 = df4['Num. Stations'].values >= 29
	
	
	df1 = df1.loc[ind1]
	df2 = df2.loc[ind2]
	df3 = df3.loc[ind3]
	df4 = df4.loc[ind4]
	
	num1 = df1['Num. Stations'].values
	mean1 = df1['Mean Observed'].values
	min1 = df1['Min Observed'].values
	max1 = df1['Max Observed'].values
	stdv1 = df1['St. Dev. Observed'].values
	bias1 = df1['Bias'].values
	rmse1 = df1['ubRMSE'].values
	label1 = df1['Date'].values
	dates1 = label1.astype('datetime64[D]')
	runs1 = df1['Run'].values
	wyrs1 = np.array([int(run[2:6]) for run in runs1])
	
	num2 = df2['Num. Stations'].values
	mean2 = df2['Mean Observed'].values
	min2 = df2['Min Observed'].values
	max2 = df2['Max Observed'].values
	stdv2 = df2['St. Dev. Observed'].values
	bias2 = df2['Bias'].values
	rmse2 = df2['ubRMSE'].values
	label2 = df2['Date'].values
	dates2 = label2.astype('datetime64[D]')
	runs2 = df2['Run'].values
	wyrs2 = np.array([int(run[2:6]) for run in runs2])
	
	num3 = df3['Num. Stations'].values
	mean3 = df3['Mean Observed'].values
	min3 = df3['Min Observed'].values
	max3 = df3['Max Observed'].values
	stdv3 = df3['St. Dev. Observed'].values
	bias3 = df3['Bias'].values
	rmse3 = df3['ubRMSE'].values
	label3 = df3['Date'].values
	dates3 = label3.astype('datetime64[D]')
	runs3 = df3['Run'].values
	wyrs3 = np.array([int(run[2:6]) for run in runs3])
	
	num4 = df4['Num. Stations'].values
	mean4 = df4['Mean Observed'].values
	min4 = df4['Min Observed'].values
	max4 = df4['Max Observed'].values
	stdv4 = df4['St. Dev. Observed'].values
	bias4 = df4['Bias'].values
	rmse4 = df4['ubRMSE'].values
	label4 = df4['Date'].values
	dates4 = label4.astype('datetime64[D]')
	runs4 = df4['Run'].values
	wyrs4 = np.array([int(run[2:6]) for run in runs4])
	
	# convert all dates to water year 2000
	dates1_2000 = np.array([dates1[i] - np.datetime64('%d-01-01' % wyrs1[i]) + np.datetime64('2000-01-01') for i in range(len(runs1))])
	dates2_2000 = np.array([dates2[i] - np.datetime64('%d-01-01' % wyrs2[i]) + np.datetime64('2000-01-01') for i in range(len(runs2))])
	dates3_2000 = np.array([dates3[i] - np.datetime64('%d-01-01' % wyrs3[i]) + np.datetime64('2000-01-01') for i in range(len(runs3))])
	dates4_2000 = np.array([dates4[i] - np.datetime64('%d-01-01' % wyrs4[i]) + np.datetime64('2000-01-01') for i in range(len(runs4))])
	
	fig, ax = plt.subplots(2,2,figsize=(11,7))
	for run in np.unique(runs1):
		label= run.replace('wy','WY').replace('-v24','')
		ind1 = runs1==run
		if method==1:
			ax[0,0].errorbar(dates1_2000[ind1],mean1[ind1],
			             yerr=stdv1[ind1],
			             fmt='o',linestyle=None,capsize=4, label=label)
		elif method==2:
			ax[0,0].errorbar(dates1_2000[ind1],mean1[ind1],
			             yerr=np.array([mean1[ind1]-min1[ind1], max1[ind1]-mean1[ind1]]),
			             fmt='o',linestyle=None,capsize=4, label=label)
		ax[1,0].errorbar(dates1_2000[ind1],bias1[ind1],yerr=rmse1[ind1],fmt='o',linestyle=None,capsize=4, label=label)
	if method==1:
		ax[0,0].set_ylabel('Depth Averaged Observed Salinity\nMean +/- Std. Dev. Along Transect (PSU)')
	elif method==2:
		ax[0,0].set_ylabel('Depth Averaged Observed Salinity\nMean, Min, and Max Along Transect (PSU)')
	ax[1,0].set_ylabel('Depth Averaged Modeled Salinity\nBias Error and Unbiased RMSE (PSU)')
	ax[0,0].set_ylim((-1,38))
	ax[1,0].set_ylim((-9.5,9.5))
	
	for run in np.unique(runs3):
		label= run.replace('wy','WY').replace('-v24','')
		ind3 = runs3==run
		if method==1:
			ax[0,1].errorbar(dates3_2000[ind3],mean3[ind3],
			             yerr=stdv3[ind3],
			             fmt='o',linestyle=None,capsize=4, label=label)
		elif method==2:
			ax[0,1].errorbar(dates3_2000[ind3],mean3[ind3],
			             yerr=np.array([mean3[ind3]-min3[ind3], max3[ind3]-mean3[ind3]]),
			             fmt='o',linestyle=None,capsize=4, label=label)
		ax[1,1].errorbar(dates3_2000[ind3],bias3[ind3],yerr=rmse3[ind3],fmt='o',linestyle=None,capsize=4, label=label)
	if method==1:
		ax[0,1].set_ylabel('Vertical Gradient (Max - Min) Observed\nMean +/- Std. Dev. Along Transect (PSU)')
	elif method==2:
		ax[0,1].set_ylabel('Vertical Gradient (Max - Min) Observed\nMean, Min, and Max Along Transect (PSU)')
	ax[1,1].set_ylabel('Vertical Gradient (Max - Min) Modeled\nBias Error and Unbiased RMSE (PSU)')
	ax[0,1].set_ylim((-2,26))
	ax[1,1].set_ylim((-9.5,9.5))
	
	date_format = mdates.DateFormatter('%b')
	for ax1 in ax.flatten():
		ax1.xaxis.set_major_formatter(date_format)
		ax1.grid()
	
	handles, labels = ax[1,1].get_legend_handles_labels()
	fig.legend(handles, labels, loc=7)
	fig.tight_layout(w_pad=3)
	fig.subplots_adjust(right=0.875)

	fig.savefig(os.path.join(plotdir,'Peterson_Error_Salinity_Method%d.png' % method))
	
	
	fig, ax = plt.subplots(2,2,figsize=(11,7))
	for run in np.unique(runs2):
		label= run.replace('wy','WY').replace('-v24','')
		ind2 = runs2==run
		if method==1:
			ax[0,0].errorbar(dates2_2000[ind2],mean2[ind2],
			             yerr=stdv2[ind2],
			             fmt='o',linestyle=None,capsize=4, label=label)
		elif method==2:
			ax[0,0].errorbar(dates2_2000[ind2],mean2[ind2],
			             yerr=np.array([mean2[ind2]-min2[ind2], max2[ind2]-mean2[ind2]]),
			             fmt='o',linestyle=None,capsize=4, label=label)
		ax[1,0].errorbar(dates2_2000[ind2],bias2[ind2],yerr=rmse2[ind2],fmt='o',linestyle=None,capsize=4, label=label)
	if method==1:
		ax[0,0].set_ylabel('Depth Averaged Observed Temperature\nMean +/- Std. Dev. Along Transect ($^o$C)')
	elif method==2:
		ax[0,0].set_ylabel('Depth Averaged Observed Temperature\nMean, Min, and Max Along Transect ($^o$C)')
	ax[1,0].set_ylabel('Depth Averaged Modeled Temperature\nBias Error and Unbiased RMSE ($^o$C)')
	ax[0,0].set_ylim((6,26))
	ax[1,0].set_ylim((-3,3))
	
	for run in np.unique(runs4):
		label= run.replace('wy','WY').replace('-v24','')
		ind4 = runs4==run
		if method==1:
			ax[0,1].errorbar(dates4_2000[ind4],mean4[ind4],
			             yerr=stdv4[ind4],
			             fmt='o',linestyle=None,capsize=4, label=label)
		elif method==2:
			ax[0,1].errorbar(dates4_2000[ind4],mean4[ind4],
			             yerr=np.array([mean4[ind4]-min4[ind4], max4[ind4]-mean4[ind4]]),
			             fmt='o',linestyle=None,capsize=4, label=label)
		ax[1,1].errorbar(dates4_2000[ind4],bias4[ind4],yerr=rmse4[ind4],fmt='o',linestyle=None,capsize=4, label=label)
	if method==1:
		ax[0,1].set_ylabel('Vertical Gradient (Max - Min) Observed\nMean +/- Std. Dev. Along Transect ($^o$C)')
	elif method==2:
		ax[0,1].set_ylabel('Vertical Gradient (Max - Min) Observed\nMean, Min, and Max Along Transect ($^o$C)')
	ax[1,1].set_ylabel('Vertical Gradient (Max - Min) Modeled\nBias Error and Unbiased RMSE ($^o$C)')
	ax[0,1].set_ylim((-0.2,4.2))
	ax[1,1].set_ylim((-2.5,2.5))
	
	date_format = mdates.DateFormatter('%b')
	for ax1 in ax.flatten():
		ax1.xaxis.set_major_formatter(date_format)
		ax1.grid()

	handles, labels = ax[1,1].get_legend_handles_labels()
	fig.legend(handles, labels, loc=7)
	fig.tight_layout(w_pad=3)
	fig.subplots_adjust(right=0.875)
	
	fig.savefig(os.path.join(plotdir,'Peterson_Error_Temperature_Method%d.png' % method))