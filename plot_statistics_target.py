import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import os, sys
from matplotlib.colors import LinearSegmentedColormap

# use this later to cyclically shift the hsv colormap
class roll_cmap(LinearSegmentedColormap):

    def __init__(self, cmap, shift):

        assert 0. < shift < 1.
        self.cmap = cmap
        self.N = cmap.N
        self.monochrome = self.cmap.monochrome
        self._x = np.linspace(0.0, 1.0, 255)
        self._y = np.roll(np.linspace(0.0, 1.0, 255),int(255.*shift))

    def __call__(self, xi, alpha=1.0, **kw):
        yi = np.interp(xi, self._x, self._y)
        return self.cmap(yi, alpha)



# markers and colors
markers = ['o','v','^','<','>','s','p','*','X','d','P','+','D','H']

"""The RMSE is also multiplied by the sign of the difference between the 
standard deviations of the model and the observations. These diagrams thus 
provide information about whether the model standard deviation is larger 
(X > 0) or smaller (X < 0) than the observations’ standard deviation, and 
if the bias is positive (Y > 0) or negative (Y < 0)"""

plotdir = 'validation_plots'

######################################
# first do salinity
######################################

figsize = (6.5,4.35)#(10,7)
bbox = (1.15,0.5)#(1.10, 0.5)
leg_font = 8
leg_loc = 'center left'
fig_font = 8
figres = 300


df = pd.read_csv('validation_stats/salinity_validation.csv')
ind = df['Run'] == 'wy2013-wy2023-v24'
df = df.loc[ind]

#crmsd is unbiased
#rmsd is full rmsd
bias = df['Bias'].values
crmsd = df['ubRMSE'].values
label = df['Station'].values
npts = len(bias)
colors = plt.cm.tab20(np.linspace(0, 1, npts))

# make unbiased RMSE negative if model standard deviation is smaller than observed standard deviation
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]     

# make labels more compact
label[label=='USGS Benicia Bridge (Upper)'] = 'USGS Benicia Bridge\n(Upper) ' 
label[label=='USGS Benicia Bridge (Lower)'] = 'USGS Benicia Bridge\n(Lower) '
label[label=='USGS San Mateo Bridge (Upper)'] = 'USGS San Mateo Bridge\n(Upper) ' 
label[label=='USGS Richmond-San Rafael Bridge (Upper)'] = 'USGS Richmond-San Rafael\nBridge (Upper) ' 
label[label=='USGS San Mateo Bridge (Lower)'] = 'USGS San Mateo Bridge\n(Lower) '
label[label=='SFEI San Mateo Bridge'] = 'SFEI San Mateo Bridge\n' 
label[label=='USGS Dumbarton Bridge (Lower)'] = 'USGS Dumbarton Bridge\n(Lower) ' 
label[label=='USGS Dumbarton Bridge (Upper)'] = 'USGS Dumbarton Bridge\n(Upper) '
label[label=='SFEI Dumbarton Bridge'] = 'SFEI Dumbarton Bridge\n'
label[label=='USGS Alcatraz'] = 'USGS Alcatraz '
label[label=='USGS Richmond-San Rafael Bridge (Lower)'] = 'USGS Richmond-San Rafael\nBridge (Lower) '
label[label=='SFEI Shoal'] = 'SFEI Shoal ' 
label[label=='SFEI Hayward'] = 'SFEI Hayward ' 
label[label=='SFEI San Leandro Marina'] = 'SFEI San Leandro Marina\n'

# add ratio of model to observed standard deviation
for ilab in range(len(label)):
	label[ilab] = label[ilab] + ('[$\sigma_m/\sigma_o$ = %0.2f]' % (mstdv[ilab]/ostdv[ilab]))

for units in [1, 0]:

	### first do it with PSU units

	if units==1:
		ulab='\n(PSU)'
		axmax = 2.2
		circs = [0.5, 1, 1.5, 2]
		ticks = [-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2]
		flab = 'With_Units'

	else:

		ulab=''
		axmax = 0.8
		circs = [0.25, 0.5, 0.75]
		ticks = [-0.75, -0.5, -0.25, 0.25, 0.5, 0.75]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv


	# sort by bias error
	ind = np.argsort(-bias)
	bias1 = bias[ind]
	crmsd1 = crmsd[ind]
	label1 = list(label[ind])
	markers1 = np.array(markers[:npts])[ind]
	colors1 = colors[ind]

	fig, ax = plt.subplots(figsize=figsize)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)
	for i in range(len(label)):
		ax.plot(crmsd1[i], bias1[i], markers1[i],
			label=label1[i],  
			color=colors1[i], markersize=10)
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.tight_layout()
	fig.savefig(os.path.join(plotdir,'Salinity_Target_%s.png' % flab), dpi=figres)

######################################
# then do temperature
######################################


figsize = (6.5,4.35)#(6.5,4)#(10,7)
bbox = (1.15,0.5)#(1.10, 0.5)
leg_font = 8
leg_loc = 'center left'
fig_font = 8

df = pd.read_csv('validation_stats/temperature_validation.csv')
ind = df['Run'] == 'wy2013-wy2023-v24'
df = df.loc[ind]


#crmsd is unbiased
#rmsd is full rmsd
bias = df['Bias'].values
crmsd = df['ubRMSE'].values
label = df['Station'].values
npts = len(bias)
colors = plt.cm.tab20(np.linspace(0, 1, npts))

# make unbiased RMSE negative if model standard deviation is smaller than observed standard deviation
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]   

# make labels more compact
label[label=='USGS Benicia Bridge (Upper)'] = 'USGS Benicia Bridge\n(Upper) ' 
label[label=='USGS Benicia Bridge (Lower)'] = 'USGS Benicia Bridge\n(Lower) '
label[label=='USGS San Mateo Bridge (Upper)'] = 'USGS San Mateo Bridge\n(Upper) ' 
label[label=='USGS Richmond-San Rafael Bridge (Upper)'] = 'USGS Richmond-San Rafael\nBridge (Upper) ' 
label[label=='USGS San Mateo Bridge (Lower)'] = 'USGS San Mateo Bridge\n(Lower) '
label[label=='SFEI San Mateo Bridge'] = 'SFEI San Mateo Bridge\n' 
label[label=='USGS Dumbarton Bridge (Lower)'] = 'USGS Dumbarton Bridge\n(Lower) ' 
label[label=='USGS Dumbarton Bridge (Upper)'] = 'USGS Dumbarton Bridge\n(Upper) '
label[label=='USGS Alcatraz'] = 'USGS Alcatraz '
label[label=='USGS Richmond-San Rafael Bridge (Lower)'] = 'USGS Richmond-San Rafael\nBridge (Lower) '
label[label=='SFEI Shoal'] = 'SFEI Shoal ' 
label[label=='SFEI Hayward'] = 'SFEI Hayward ' 
label[label=='SFEI San Leandro Marina'] = 'SFEI San Leandro\nMarina '
label[label=='SFEI Dumbarton Bridge'] = 'SFEI Dumbarton Bridge\n'

# add ratio of model to observed standard deviation
for ilab in range(len(label)):
	label[ilab] = label[ilab] + ('[$\sigma_m/\sigma_o$ = %0.2f]' % (mstdv[ilab]/ostdv[ilab]))



for units in [1, 0]:

	### first do it with oC units

	if units==1:
		ulab='\n($^o$C)'
		axmax = 1.6
		circs = [0.5, 1, 1.5]
		ticks = [-1.5, -1, -0.5, 0.5, 1, 1.5]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 0.8
		circs = [0.25, 0.5, 0.75]
		ticks = [-0.75, -0.5, -0.25, 0.25, 0.5, 0.75]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv

	# sort by bias error
	ind = np.argsort(-bias)
	bias1 = bias[ind]
	crmsd1 = crmsd[ind]
	label1 = list(label[ind])
	markers1 = np.array(markers[:npts])[ind]
	colors1 = colors[ind]

	fig, ax = plt.subplots(figsize=figsize)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)
	for i in range(len(label)):
		ax.plot(crmsd1[i], bias1[i], markers1[i],
			label=label1[i],  
			color=colors1[i], markersize=10)
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.tight_layout()
	fig.savefig(os.path.join(plotdir,'Temperature_Target_%s.png' % flab), dpi=figres)



######################################
# then do ADCP
######################################

south_adcps = ['SFB1301', 'SFB1302', 'SFB1304', 'SFB1305', 'SFB1306', 'SFB1307', 'SFB1308']
central_adcps = ['SFB1202','SFB1203','SFB1204','SFB1205','SFB1206','SFB1207','SFB1208','SFB1209',
                 'SFB1210','SFB1211','SFB1212','SFB1213','SFB1214','SFB1215','SFB1216','SFB1217',
                 'SFB1218','SFB1219','SFB1309','SFB1310','SFB1311','SFB1312']
coastal_adcps = ['SFB1201', 'SFB1220', 'SFB1221', 'SFB1222', 'SFB1223']
north_adcps = ['SFB1313','SFB1314','SFB1315','SFB1316','SFB1317','SFB1318','SFB1319','SFB1320',
               'SFB1322','SFB1323','SFB1324','SFB1325','SFB1326','SFB1327','SFB1328','SFB1329',
               'SFB1330','SFB1331','SFB1332']

df = pd.read_csv('validation_stats/adcp_principal_validation.csv')

#crmsd is unbiased
#rmsd is full rmsd
bias = df['Bias'].values
crmsd = df['ubRMSE'].values 
label = df['Station'].values
npts = len(bias)


# trim the labels just for identifying adcp region
label1 = []
for lab in label:
	label1.append(lab.split()[0])

# make unbiased RMSE negative if model standard deviation is smaller than observed standard deviation
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]   

# find indices of the different region adcps
isouth =[]
icentral = []
icoastal = []
inorth = []
for ilabel in range(len(label1)):
	if label1[ilabel] in south_adcps:
		isouth.append(ilabel)
	elif label1[ilabel] in central_adcps:
		icentral.append(ilabel)
	elif label1[ilabel] in coastal_adcps:
		icoastal.append(ilabel)
	elif label1[ilabel] in north_adcps:
		inorth.append(ilabel)

# add carriage returns where appropriate 
label[label=='SFB1301 (Dumbarton Bridge)']                                    = 'SFB1301 (Dumbarton Bridge)\n'
label[label=='SFB1302 (Redwood Point, 1.7 nm E of)']                          = 'SFB1302 (Redwood Point,\n1.7 nm E of) '
label[label=='SFB1304 (Redwood Creek)']                                       = 'SFB1304 (Redwood Creek)\n'
label[label=='SFB1305 (San Mateo Bridge)']                                    = 'SFB1305 (San Mateo Bridge)\n'
label[label=='SFB1306 (Anchorage 138)']                                       = 'SFB1306 (Anchorage 138)\n'
label[label=='SFB1307 (Mulford Gardens Channel Approach)']                    = 'SFB1307 (Mulford Gardens\nChannel Approach) '
label[label=='SFB1308 (Hunters Point, 1.6 nm SE of)']                         = 'SFB1308 (Hunters Point, 1.6\nnm SE of) '
label[label=='SFB1202 (Golden Gate Bridge)']                                  = 'SFB1202 (Golden Gate\nBridge) '
label[label=='SFB1215 (Brooklyn Basin)']                                      = 'SFB1215 (Brooklyn Basin)\n'
label[label=='SFB1216 (Alameda Estuary, SE End)']                             = 'SFB1216 (Alameda Estuary,\nSE End) '
label[label=='SFB1217 (Rincon Point)']                                        = 'SFB1217 (Rincon Point)\n'
label[label=='SFB1218 (Emmeryville Marina)']                                  = 'SFB1218 (Emmeryville\nMarina) '
label[label=='SFB1219 (Richardson Bay)']                                      = 'SFB1219 (Richardson Bay)\n'
label[label=='SFB1309 (Point Chauncey, 1.3 nm E of.)']                        = 'SFB1309 (Point Chauncey,\n1.3 nm E of.) '
label[label=='SFB1310 (Point Chauncey, 1.25 miles N of.)']                    = 'SFB1310 (Point Chauncey,\n1.25 miles N of.) '
label[label=='SFB1311 (Red Rock, 0.2 nm E of.)']                              = 'SFB1311 (Red Rock, 0.2 nm\nE of.) '
label[label=='SFB1312 (Point San Pablo, Midchannel)']                         = 'SFB1312 (Point San Pablo,\nMidchannel) '
label[label=='SFB1201 (San Francisco Bay Entrance)']                          = 'SFB1201 (San Francisco Bay\nEntrance) '
label[label=='SFB1220 (Pt Bonita, 0.95 nm SSE)']                              = 'SFB1220 (Pt Bonita, 0.95\nnm SSE) '
label[label=='SFB1221 (SF Bar)']                                              = 'SFB1221 (SF Bar) '
label[label=='SFB1222 (SF Buoy)']                                             = 'SFB1222 (SF Buoy) '
label[label=='SFB1223 (Pt. San Pedro, 8.8 SSE of)']                           = 'SFB1223 (Pt. San Pedro, 8.8\nSSE of) '
label[label=='SFB1313 (Petaluma River approach (Buoys 3 and 4))']             = 'SFB1313 (Petaluma River\napproach (Buoys 3 and 4))\n'
label[label=='SFB1314 (Pinole Point, 1.27 nmi. NNW of)']                      = 'SFB1314 (Pinole Point, 1.27\nnmi. NNW of) '
label[label=='SFB1315 (Pinole Shoal)']                                        = 'SFB1315 (Pinole Shoal)\n'
label[label=='SFB1316 (Davis Point, 1.0 nmi. NW of)']                         = 'SFB1316 (Davis Point, 1.0\nnmi. NW of) '
label[label=='SFB1317 (Mare Island Strait, Pier 34, NE of)']                  = 'SFB1317 (Mare Island Strait,\nPier 34, NE of) '
label[label=='SFB1318 (I-80 Carquinez Bridge)']                               = 'SFB1318 (I-80 Carquinez\nBridge) '
label[label=='SFB1319 (Carquinez Strait)']                                    = 'SFB1319 (Carquinez Strait)\n'
label[label=='SFB1320 (Dillon Point)']                                        = 'SFB1320 (Dillon Point)\n'
label[label=='SFB1322 (Grizzly Bay, entrance)']                               = 'SFB1322 (Grizzly Bay,\nentrance) '
label[label=='SFB1323 (Roe Island Channel)']                                  = 'SFB1323 (Roe Island\nChannel) '
label[label=='SFB1324 (Middle Point Lt., 0.18 nmi. NNW of)']                  = 'SFB1324 (Middle Point Lt.,\n0.18 nmi. NNW of) '
label[label=='SFB1325 (Simmons Point 0.6 nm ESE of)']                         = 'SFB1325 (Simmons Point 0.6\nnm ESE of) '
label[label=='SFB1326 (New York Slough)']                                     = 'SFB1326 (New York Slough)\n'
label[label=='SFB1327 (Antioch Point)']                                       = 'SFB1327 (Antioch Point)\n'
label[label=='SFB1328 (West Island, N of)']                                   = 'SFB1328 (West Island, N of)\n'
label[label=='SFB1329 (Route 160 Bridge)']                                    = 'SFB1329 (Route 160 Bridge)\n'
label[label=='SFB1330 (Sacramento River Entrance, 0.7nm SW of Chain Island)'] = 'SFB1330 (Sacramento River\nEntrance, 0.7nm SW of Chain\nIsland) '
label[label=='SFB1331 (Point Sacramento, 0.2 nm NE of)']                      = 'SFB1331 (Point Sacramento,\n0.2 nm NE of) '
label[label=='SFB1332 (Sacramento River, Light 14)']                          = 'SFB1332 (Sacramento River,\nLight 14) '


# now add a carriage return to the labels to make more horizontal space
#label1 = [lab.replace(' (','\n(') for lab in label]
#label = label1

# add ratio of model to observed standard deviation
for ilab in range(len(label)):
	label[ilab] = label[ilab] + ('[$\sigma_m/\sigma_o$ = %0.2f]' % (mstdv[ilab]/ostdv[ilab]))


bias_all = bias.copy()
crmsd_all = crmsd.copy()
label_all = label.copy()

### first do it with m/s units

figsize = {'Central' : (6.5,3.65), 'Coastal' : (6.5,3.25), 'South' : (6.5, 3.25), 'North' : (6.5, 6.5)}
bbox = (1.2, 0.5)
leg_font = 8
leg_loc = 'center left'
fig_font = 8

for units in [1, 0]:

	### first do it with m/s units

	if units==1:
		ulab='\n(m/s)'
		axmax = 0.525
		circs = [0.1, 0.2, 0.3, 0.4, 0.5]
		ticks = [-0.5, -0.4, -0.3, -0.2, -0.1, 0.1, 0.2, 0.3, 0.4, 0.5]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 0.8
		circs = [0.25, 0.5, 0.75]
		ticks = [-0.75, -0.5, -0.25, 0.25, 0.5, 0.75]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias_all = bias_all/ ostdv
		crmsd_all = crmsd_all / ostdv



	for i, region in zip([inorth, icentral, icoastal, isouth], ['North','Central','Coastal','South']):

		# select adcp's in this region
		label = np.array(label_all)[i]
		bias = bias_all[i]
		crmsd = crmsd_all[i]

		# colors
		npts = len(bias)
		colors = plt.cm.tab20(np.linspace(0, 1, npts))

		# sort by bias error
		ind = np.argsort(-bias)
		bias = bias[ind]
		crmsd = crmsd[ind]
		label = list(label[ind])
		colors1 = colors[ind]

		if region=='North':
			fig, ax1 = plt.subplots(3,1,figsize=figsize[region], height_ratios=[1,10,1])
			ax = ax1[1]
			ax1[0].axis('off')
			ax1[2].axis('off')
		else:
			fig, ax = plt.subplots(figsize=figsize[region])
		ax.spines['left'].set_position('center') 
		ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
		ax.spines[['right', 'top']].set_visible(False)
		for i in range(len(label)):
			ax.plot(crmsd[i], bias[i], 'o',#markers[i],
				label=label[i],  
				color=colors1[i], markersize=10)
		ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
		ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
		ax.yaxis.set_label_coords(0.5, 1.02)
		ax.xaxis.set_label_coords(1.02, 0.5)
		x=np.arange(-axmax,axmax+0.0001,0.0001)
		for r in circs:
			y = np.sqrt(r**2 - x**2)
			ax.plot(x,y,'k--',alpha=0.25)
			ax.plot(x,-y,'k--',alpha=0.25)
		ax.set_ylim((-axmax,axmax))
		ax.set_xlim((-axmax,axmax))
		ax.set_xticks(ticks)
		ax.set_yticks(ticks)
		ax.tick_params(axis='both', labelsize=fig_font)
		ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
			fontsize=leg_font)
		fig.tight_layout()
		fig.savefig(os.path.join(plotdir,'Velocity_Target_%s_Region_%s.png' % (region,flab)), dpi=figres)

#######################
# now do the peterson
#######################

# depth average salinity

figsize = (7.5,8)
w_pad=0.35
h_pad=0.2
bbox = (1, 0)
leg_font = 8
leg_loc = 'lower right'
fig_font = 8

cmap = plt.cm.hsv_r
cmap_rolled = roll_cmap(cmap, shift=0.65)


df = pd.read_csv('validation_stats/salinity_transects_mean.csv')
ind = df['Num. Stations']>=29
df = df.loc[ind]

bias = df['Bias'].values
crmsd = df['ubRMSE'].values 
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]

date = df['Date'].values.astype('datetime64[D]') 
runs = df['Run'].values
runs = [int(run.replace('wy','').replace('-v24','')) for run in runs] # convert wy2013-v24 to integer 2013, etc

year = date.astype('datetime64[Y]').astype(str).astype(int)
jan1 = np.array(['%d-01-01' % yr for yr in year]).astype('datetime64[D]')
day_of_year = (date - jan1)/np.timedelta64(1,'D') + 1


for units in [1,0]:

	if units==1:
		ulab='\n(PSU)'
		axmax = 6.5
		circs = [2, 4, 6]
		ticks = [-6, -4, -2, 2, 4, 6]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 0.8
		circs = [0.25, 0.5, 0.75]
		ticks = [-0.75, -0.5, -0.25, 0.25, 0.5, 0.75]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv

	fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
	fig.set_constrained_layout_pads(w_pad=w_pad, h_pad=h_pad)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)


	for irun, run in enumerate(np.unique(runs)):

		marker = markers[irun]
		ind = runs == run
		bias1 = bias[ind]
		crmsd1 = crmsd[ind]
		ostdv1 = ostdv[ind]
		mstdv1 = mstdv[ind]
		day_of_year1 = day_of_year[ind]

		ax.plot([],[], marker, linewidth=0, color='k', label='WY%d' %run)
		im = ax.scatter(crmsd1, bias1, c=day_of_year1, marker=marker, linewidth=0, cmap=cmap_rolled, vmin=1, vmax=365)
		
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	fig.colorbar(im, shrink=0.5, label='Day of Year', orientation='horizontal')
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.savefig(os.path.join(plotdir,'Salinity_Peterson_Average_Target_%s.png' % flab), dpi=figres)

figsize = (7.5,8)
w_pad=0.35
h_pad=0.2
bbox = (1, 0)
leg_font = 8
leg_loc = 'lower right'
fig_font = 8

cmap = plt.cm.hsv_r
cmap_rolled = roll_cmap(cmap, shift=0.65)

# max minum min salinity

df = pd.read_csv('validation_stats/salinity_transects_diff.csv')
ind = df['Num. Stations']>=29
df = df.loc[ind]

bias = df['Bias'].values
crmsd = df['ubRMSE'].values 
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]

date = df['Date'].values.astype('datetime64[D]') 
runs = df['Run'].values
runs = [int(run.replace('wy','').replace('-v24','')) for run in runs] # convert wy2013-v24 to integer 2013, etc

year = date.astype('datetime64[Y]').astype(str).astype(int)
jan1 = np.array(['%d-01-01' % yr for yr in year]).astype('datetime64[D]')
day_of_year = (date - jan1)/np.timedelta64(1,'D') + 1


for units in [1,0]:

	if units==1:
		ulab='\n(PSU)'
		axmax = 6.5
		circs = [2, 4, 6]
		ticks = [-6, -4, -2, 2, 4, 6]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 2.2
		circs = [0.5, 1, 1.5, 2.0]
		ticks = [-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv

	fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
	fig.set_constrained_layout_pads(w_pad=w_pad, h_pad=h_pad)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)


	for irun, run in enumerate(np.unique(runs)):

		marker = markers[irun]
		ind = runs == run
		bias1 = bias[ind]
		crmsd1 = crmsd[ind]
		ostdv1 = ostdv[ind]
		mstdv1 = mstdv[ind]
		day_of_year1 = day_of_year[ind]

		ax.plot([],[], marker, linewidth=0, color='k', label='WY%d' %run)
		im = ax.scatter(crmsd1, bias1, c=day_of_year1, marker=marker, linewidth=0, cmap=cmap_rolled, vmin=1, vmax=365)
		
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	fig.colorbar(im, shrink=0.5, label='Day of Year', orientation='horizontal')
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.savefig(os.path.join(plotdir,'Salinity_Peterson_Max-Min_Target_%s.png' % flab), dpi=figres)


# depth average temperature

figsize = (7.5,8)
w_pad=0.35
h_pad=0.2
bbox = (1, 0)
leg_font = 8
leg_loc = 'lower right'
fig_font = 8

cmap = plt.cm.hsv_r
cmap_rolled = roll_cmap(cmap, shift=0.65)


df = pd.read_csv('validation_stats/temperature_transects_mean.csv')
ind = df['Num. Stations']>=29
df = df.loc[ind]

bias = df['Bias'].values
crmsd = df['ubRMSE'].values 
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]

date = df['Date'].values.astype('datetime64[D]') 
runs = df['Run'].values
runs = [int(run.replace('wy','').replace('-v24','')) for run in runs] # convert wy2013-v24 to integer 2013, etc

year = date.astype('datetime64[Y]').astype(str).astype(int)
jan1 = np.array(['%d-01-01' % yr for yr in year]).astype('datetime64[D]')
day_of_year = (date - jan1)/np.timedelta64(1,'D') + 1


for units in [1,0]:

	if units==1:
		ulab='\n($^o$C)'
		axmax = 2.2
		circs = [0.5, 1, 1.5, 2]
		ticks = [-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 3.75
		circs = [1, 2, 3]
		ticks = [-3, -2, -1, 1, 2, 3]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv

	fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
	fig.set_constrained_layout_pads(w_pad=w_pad, h_pad=h_pad)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)


	for irun, run in enumerate(np.unique(runs)):

		marker = markers[irun]
		ind = runs == run
		bias1 = bias[ind]
		crmsd1 = crmsd[ind]
		ostdv1 = ostdv[ind]
		mstdv1 = mstdv[ind]
		day_of_year1 = day_of_year[ind]

		ax.plot([],[], marker, linewidth=0, color='k', label='WY%d' %run)
		im = ax.scatter(crmsd1, bias1, c=day_of_year1, marker=marker, linewidth=0, cmap=cmap_rolled, vmin=1, vmax=365)
		
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	fig.colorbar(im, shrink=0.5, label='Day of Year', orientation='horizontal')
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.savefig(os.path.join(plotdir,'Temperature_Peterson_Average_Target_%s.png' % flab), dpi=figres)

figsize = (7.5,8)
w_pad=0.35
h_pad=0.2
bbox = (1, 0)
leg_font = 8
leg_loc = 'lower right'
fig_font = 8

cmap = plt.cm.hsv_r
cmap_rolled = roll_cmap(cmap, shift=0.65)

# max minum min temperature

df = pd.read_csv('validation_stats/temperature_transects_diff.csv')
ind = df['Num. Stations']>=29
df = df.loc[ind]

bias = df['Bias'].values
crmsd = df['ubRMSE'].values 
ostdv = df['St. Dev. Observed'].values
mstdv = df['St. Dev. Modeled'].values
ind = mstdv<ostdv
crmsd[ind] = -1*crmsd[ind]

date = df['Date'].values.astype('datetime64[D]') 
runs = df['Run'].values
runs = [int(run.replace('wy','').replace('-v24','')) for run in runs] # convert wy2013-v24 to integer 2013, etc

year = date.astype('datetime64[Y]').astype(str).astype(int)
jan1 = np.array(['%d-01-01' % yr for yr in year]).astype('datetime64[D]')
day_of_year = (date - jan1)/np.timedelta64(1,'D') + 1


for units in [1,0]:

	if units==1:
		ulab='\n($^o$C)'
		axmax = 1.2
		circs = [0.25, 0.5, 0.75, 1]
		ticks = [-1, -0.75, -0.5, -0.25, 0.25, 0.5, 0.75, 1]
		flab = 'With_Units'

	else:
		ulab=''
		axmax = 3.5
		circs = [1, 2, 3]
		ticks = [-3, -2, -1, 1, 2, 3]
		flab = 'Normalized'

		# for unitless plot, normalize by standard deviation of observations
		bias = bias/ ostdv
		crmsd = crmsd / ostdv

	fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
	fig.set_constrained_layout_pads(w_pad=w_pad, h_pad=h_pad)
	ax.spines['left'].set_position('center') 
	ax.spines['bottom'].set_position('zero')  # Move x-axis to y=0
	ax.spines[['right', 'top']].set_visible(False)


	for irun, run in enumerate(np.unique(runs)):

		marker = markers[irun]
		ind = runs == run
		bias1 = bias[ind]
		crmsd1 = crmsd[ind]
		ostdv1 = ostdv[ind]
		mstdv1 = mstdv[ind]
		day_of_year1 = day_of_year[ind]

		ax.plot([],[], marker, linewidth=0, color='k', label='WY%d' %run)
		im = ax.scatter(crmsd1, bias1, c=day_of_year1, marker=marker, linewidth=0, cmap=cmap_rolled, vmin=1, vmax=365)
		
	ax.set_xlabel('ubRMSE%s' % ulab, ha='left', fontsize=fig_font)
	ax.set_ylabel('bias%s' % ulab, rotation=0, fontsize=fig_font)
	ax.yaxis.set_label_coords(0.5, 1.02)
	ax.xaxis.set_label_coords(1.02, 0.5)
	x=np.arange(-axmax,axmax+0.0001,0.0001)
	for r in circs:
		y = np.sqrt(r**2 - x**2)
		ax.plot(x,y,'k--',alpha=0.25)
		ax.plot(x,-y,'k--',alpha=0.25)
	ax.set_ylim((-axmax,axmax))
	ax.set_xlim((-axmax,axmax))
	ax.set_xticks(ticks)
	ax.set_yticks(ticks)
	ax.tick_params(axis='both', labelsize=fig_font)
	fig.colorbar(im, shrink=0.5, label='Day of Year', orientation='horizontal')
	ax.legend(bbox_to_anchor=bbox, loc=leg_loc, 
		fontsize=leg_font)
	fig.savefig(os.path.join(plotdir,'Temperature_Peterson_Max-Min_Target_%s.png' % flab), dpi=figres)
