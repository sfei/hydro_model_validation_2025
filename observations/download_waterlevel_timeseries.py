import os, sys
from stompy.io.local import noaa_coops
import numpy as np
import pandas as pd

# notes from screen printout:
# Station 9415020, Name=Point Reyes, Lat=37.994200, Lon=-122.973600
# Station 9414863, Name=Richmond, Lat=37.928300, Lon=-122.400000
# Station 9414750, Name=Alameda, Lat=37.772000, Lon=-122.300300
# Station 9414523, Name=Redwood City, Lat=37.506800, Lon=-122.211900

stations = ["9415102"]#,"9414290","9415144", "9415020","9414863","9414750","9414523"]

start_date = np.datetime64('2012-01-01')
end_date = np.datetime64('2024-01-01')

for station in stations:

    dat=noaa_coops.coops_dataset_product(station=station,
                                         product="water_level",
                                         start_date=start_date,
                                         end_date=end_date,
                                         days_per_request=31)

    # print some useful info to screen 
    print('Station %s, Name=%s, Lat=%0.6f, Lon=%0.6f' % (dat.station.values[0],
                                                         dat.name.values[0], 
                                                         dat.lat.values[0],
                                                         dat.lon.values[0]))

    # get time
    if dat.time.timezone=='UTC':
        time_UTC = dat.time.values
    else:
        raise Exception('Expected timezone to be UTC, got %s instead' % dat.time.timezone)

    # get waterlevel
    waterlevel = dat.water_level.values[0,:]

    # load up and save pandas dataframe
    df=pd.DataFrame()
    df['time_UTC'] = time_UTC
    df['waterlevel_m'] = waterlevel
    df.to_csv(os.path.join('noaa_waterlevel',"noaa%s.csv"%station))