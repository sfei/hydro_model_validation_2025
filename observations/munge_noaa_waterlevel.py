
'''
start with SFEI L2 and L3 mooring data found on the SFEI google drive here:
"\1_Nutrient_Share\1_Projects\01_Monitoring\Active_FY14_Moored_Sensor\Data\Continuous Data\EXO\data\"
and clean by hand to create L4 
'''

import os, sys, shutil
import pandas as pd
import xarray as xr
import numpy as np
import matplotlib.pylab as plt

# weirdly, the water level gage at port chicago seems
# to have been displaced vertically during a 2 month
# period in 2015. let's just throw out this data instead
# of trying to correct the datum to match the rest of the
# timeseries

orig_fn = "noaa_waterlevel/noaa9415144.csv"
copy_fn = "noaa_waterlevel/noaa9415144_raw.csv"
shutil.copyfile(orig_fn, copy_fn)

df = pd.read_csv(orig_fn)

time=df['time_UTC'].values.astype('datetime64[ns]')
waterlevel=df['waterlevel_m'].values

ind = np.logical_and(time<=np.datetime64('2015-05-01'),
	              time>=np.datetime64('2015-03-01'))
waterlevel[ind]=np.nan

df['waterlevel_m']=waterlevel

df.to_csv(orig_fn)

