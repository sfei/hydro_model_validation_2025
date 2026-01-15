"""
Validate against time series of salinity from USGS sites.

Data sources:
 https://waterdata.usgs.gov/nwis/uv?site_no=11162765
 San Mateo Bridge
 Specific conductance at two elevations.
   (uS/cm at 25degC)
 Appears to cover 2007 to present.

 https://waterdata.usgs.gov/nwis/uv?site_no=373025122065901 
 Old Dumbarton Bridge near Newark
 Just has a pressure gage
 Appears to cover 2010 through present.
 On NWIS mapper, this is the eastern station of the two on Dumbarton Br

 https://waterdata.usgs.gov/nwis/inventory?agency_code=USGS&site_no=373015122071000
 Dumbarton Bridge
 This has temp, cond., turbidity, depth, but only turbidity is available before
 Oct 2013, so overall not useful.

 https://waterdata.usgs.gov/nwis/inventory?agency_code=USGS&site_no=374811122235001
 Pier 17, San Francisco 
 Dec 2013 is earliest data.

 https://waterdata.usgs.gov/nwis/uv?site_no=374938122251801
 Alcatraz Island
 Has salinity, spec. cond., includes all of wy2013.

 https://waterdata.usgs.gov/nwis/uv?site_no=375607122264701
 Richmond-San Rafael Bridge
 Two elevations of temp, cond, 2007 to present.

"""
import sys
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from stompy.io.local import usgs_nwis
from stompy import utils
import xarray as xr
import utm

stations = ["11455420", # rio vista
"11337190"]
#"11455780"], # benicia bridge
#            "11162765",
#            "374938122251801",
#            "375607122264701",
#            "11169750",
#            "373015122071000"]

# list of consecutive time windows that exclude daylight savings time
time_windows = [
# DST = 2012-03-11
['2012-03-12','2013-03-09'],
# DST = 2013-03-10
['2013-03-11','2014-03-08'],
# DST = 2014-03-09 
['2014-03-10','2015-03-07'],
# DST = 2015-03-08 
['2015-03-09','2016-03-12'],
# DST = 2016-03-13
['2016-03-14','2017-03-11'],
# DST = 2017-03-12
['2017-03-13','2018-03-10'],
# DST = 2018-03-11
['2018-03-12','2019-03-09'],
# DST = 2019-03-10
['2019-03-11','2020-03-07'],
# DST = 2020-03-08 
['2020-03-09','2021-03-13'],
# DST = 2021-03-14
['2021-03-15','2022-03-12'],
# DST = 2022-03-13
['2022-03-14','2023-03-11'],
# DST = 2023-03-12
['2023-03-13','2024-03-09']]
# DST = 2024-03-10

for station in stations:

    print(station)

    itw = 0
    for time_window in time_windows:

        print('%s to %s' % (time_window[0],time_window[1]))

        start_time = np.datetime64(time_window[0])
        stop_time = np.datetime64(time_window[1])
        
        dat=usgs_nwis.nwis_dataset(station,
                                      start_time, stop_time,
                                      products=[10,95,90860],
                                      days_per_request=20)
        if dat is None:
            
            print('no data found for station %s time window %s to %s, moving on ...' % (station, time_window[0],time_window[1]))
            df = None

        else:

            itw=itw+1

            usgs_nwis.add_salinity(dat)

            df=pd.DataFrame()
            if dat.tz_cd=='UTC':
                df['time_UTC'] = dat.time.values
            elif dat.tz_cd=='PST':
                df['time_UTC'] = dat.time.values + np.timedelta64(8,'h')
            else:
                raise Exception('Expecting UTC or PST, got other time zone')
            if 'temperature_water' in dat:
                df['temp_oC'] = dat.temperature_water.values
            if 'temperature_water_01' in dat:
                df['temp_01_oC'] = dat.temperature_water_01.values
            if 'salinity' in dat:
                df['salt_PSU'] = dat.salinity.values
            if 'salinity_01' in dat:
                df['salt_01_PSU'] = dat.salinity_01.values

            dat.close()

        if not (df is None):

            if itw==1:
                df1 = df.copy()
            else:
                df1 = pd.concat([df1,df], ignore_index=True)

        df1.to_csv(os.path.join('usgs_mooring',"usgs%s.csv"%station))
