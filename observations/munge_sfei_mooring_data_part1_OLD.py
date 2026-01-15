
'''
start with SFEI L2 and L3 mooring data found on the SFEI google drive here:
"\1_Nutrient_Share\1_Projects\01_Monitoring\Active_FY14_Moored_Sensor\Data\Continuous Data\EXO\data\"
and clean by hand to create L4 
'''

import os, sys
import pandas as pd
import xarray as xr
import numpy as np
import matplotlib.pylab as plt

sites=['DMB','SM','ALV','COY','GL','HAY',
       'MOW','NW','POND','SHL','SLM',
       'SP4','SP8']

lastone=False
for site in sites:
	df2 = pd.read_csv(os.path.join('sfei_mooring','%s_all_data_L2.csv' % site))
	time2 = df2['dt'].values.astype('datetime64[ns]') # this converts to UTC
	day2 = (time2-np.datetime64('2000-01-01'))/np.timedelta64(1,'D')
	salt2 = df2['S_PSU'].values
	temp2 = df2['T_degC'].values
	
	df3 = pd.read_csv(os.path.join('sfei_mooring','%s_all_data_L3.csv' % site))
	time3 = df3['dt'].values.astype('datetime64[ns]') # this converts to UTC
	day3 = (time3-np.datetime64('2000-01-01'))/np.timedelta64(1,'D')
	salt3 = df3['S_PSU'].values
	temp3 = df3['T_degC'].values
	
	fig, ax = plt.subplots(2,1,figsize=(11,8.5),constrained_layout=True)
	ax[0].plot(day2, temp2, 'b', label='L2 temp')
	ax[0].plot(day3, temp3, 'r', label='L3 temp')
	ax[1].plot(day2, salt2, 'b', label='L2 salt')
	ax[1].plot(day3, salt3, 'r', label='L3 salt')
	ax[0].set_title(site)
	ax[0].set_ylabel('Temp (oC)')
	ax[1].set_ylabel('Salt (psu)')
	
	day4 = day3.copy()
	time4 = time3.copy()
	temp4 = temp3.copy()
	salt4 = salt3.copy()
	
	if site=='SM':
		ind = day3<=6144
		temp4[ind]=np.nan
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=6701.212780597666, day3<=6701.238590462462)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=6888.55705904561,  day3<=6888.578566632239)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=6908.580949414314, day3<=6908.596125307651)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7190.4425075486315,day3<=7191.19574302031)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7303.540541557587, day3<=7303.585321107801)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7420.195121955195, day3<=7420.293870612527)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7487.516762353674, day3<=7487.649680013627)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8076.564967267044, day3<=8110.21922864728)
		salt4[ind]=np.nan
	elif site=='DMB':
		# temperature looks ok but salt looks like total garbage at dumbarton
		salt4[:]=np.nan 
	elif site=='GL':
		ind = np.logical_and(day3>=8180.518597132854, day3<=8181.425399956744)
		temp4[ind]=np.nan
	elif site=='HAY':
		ind = np.logical_and(day3>=8166.3072787571155, day3<=8166.393058932311)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8312.720079023316, day3<=8312.758764246973)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8383.347212530913, day3<=8383.749912546857)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8446.706795061069, day3<=8446.76011039664)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8489.610396337113, day3<=8497.84494136398)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8509.707361197865, day3<=8509.753443157493)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8551.383270088054, day3<=8551.497618300611)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8580.654562192287, day3<=8580.688382322181)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8628.462811350075, day3<=8628.845800982512)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8683.71725369245,  day3<=8683.740001989469)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8705.724346910622, day3<=8705.861059867617)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8769.675363454928, day3<=8769.928994506703)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=8802.716294179556, day3<=8802.759205669148)
		temp4[ind]=np.nan
		ind = np.logical_and(day3>=7766.58131317404, day3<=7822.96201358864)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8487.308477013214, day3<=8531.070959012823)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8383.425437794718, day3<=8383.49176802357)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8446.72736714169 , day3<=8446.741764803572)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8705.758906735937, day3<=8705.845306629708)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=8769.72663750757 , day3<=8769.918110153189)
		salt4[ind]=np.nan
	elif site=='SHL':
		ind = np.logical_and(day3>=7704.674801818561, day3<=7704.835806947453)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7767.578542852094, day3<=7789.991498241632)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7790.467571854753, day3<=7790.500874119874)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7798.197006777674, day3<=7798.221979625519)
		salt4[ind]=np.nan
		ind = np.logical_and(day3>=7802.736427521595, day3<=7802.773140024998)
		salt4[ind]=np.nan 
		ind = np.logical_and(day3>=7803.154607181238, day3<=7803.264356183662)
		salt4[ind]=np.nan 
		ind = np.logical_and(day3>=8383.711082394448, day3<=8384.286950486605)
		salt4[ind]=np.nan
	elif site=='SLM':
		ind = np.logical_and(day3>=7766.632311556042, day3<=7790.055121033346)
		salt4[ind]=np.nan
		#lastone=True
	elif site in ['ALV','COY','MOW','NW','POND','SP4','SP8']:
		pass

	ax[0].plot(day4, temp4, 'gold', label='L4 temp')
	ax[1].plot(day4, salt4, 'gold', label='L4 salt')
	ax[0].legend()
	ax[1].legend()
	ax[1].set_xlabel('days since 2000-01-01 00:00:00')
	fig.savefig(os.path.join('sfei_mooring','%s_L2_L3_L4.png' % site))
	
	df = pd.DataFrame(columns=['time_UTC','salt_PSU','temp_oC'])
	df['time_UTC'] = time4
	df['salt_PSU'] = salt4
	df['temp_oC']  = temp4
	df.to_csv(os.path.join('sfei_mooring','%s_all_data_L4.csv' % site))

	if lastone:
		plt.show()
		sys.exit()
	else:
		plt.close('all')




