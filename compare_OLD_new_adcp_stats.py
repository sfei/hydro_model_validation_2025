
import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import os, sys

df_new = pd.read_csv(os.path.join('validation_stats','adcp_principal_validation.csv'))
df_old = pd.read_csv(os.path.join('validation_stats','adcp_principal_validation_OLD.csv'))


fig, ax = plt.subplots(2,3,figsize=(12,8),constrained_layout=True)
ms = 10
alph = 0.5
stat = 'Skill'
smin = 0.7
smax = 1.1
irow = 0
icol = 0
igood = df_new[stat]>df_old[stat]
iok = df_new[stat]==df_old[stat]
ibad = df_new[stat]<df_old[stat]
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms)
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
stat = 'r2'
smin = 0.7
smax = 1.1
irow = 0
icol = 1
igood = df_new[stat]>df_old[stat]
iok = df_new[stat]==df_old[stat]
ibad = df_new[stat]<df_old[stat]
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms)
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
stat = 'Bias'
smin = -0.09
smax = 0.09
irow = 1
icol = 0
igood = np.abs(df_new[stat])<np.abs(df_old[stat])
iok = np.abs(df_new[stat])==np.abs(df_old[stat])
ibad = np.abs(df_new[stat])>np.abs(df_old[stat])
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms)
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
stat = 'ubRMSE'
smin = 0
smax = 0.5
irow = 1
icol = 1
igood = df_new[stat]<df_old[stat]
iok = df_new[stat]==df_old[stat]
ibad = df_new[stat]>df_old[stat]
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms)
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
stat = 'Amplitude'
smin = 0.2
smax = 1.6
irow = 0
icol = 2
igood = np.abs(df_new[stat]-1)<np.abs(df_old[stat]-1)
iok = np.abs(df_new[stat]-1)==np.abs(df_old[stat]-1)
ibad = np.abs(df_new[stat]-1)>np.abs(df_old[stat]-1)
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms)
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms)
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
stat = 'Lag (min)'
smin = -120
smax = 40
irow = 1
icol = 2
igood = np.abs(df_new[stat])<np.abs(df_old[stat])
iok = np.abs(df_new[stat])==np.abs(df_old[stat])
ibad = np.abs(df_new[stat])>np.abs(df_old[stat])
ax[irow,icol].plot(df_old[stat].loc[igood],df_new[stat].loc[igood],'m.',alpha=alph,markersize=ms,label='new is better')
ax[irow,icol].plot(df_old[stat].loc[iok],df_new[stat].loc[iok],'.',color='gold',alpha=alph,markersize=ms,label='new and old are same')
ax[irow,icol].plot(df_old[stat].loc[ibad],df_new[stat].loc[ibad],'c.',alpha=alph,markersize=ms,label='new is worse')
ax[irow,icol].set_xlim((smin,smax))
ax[irow,icol].set_ylim((smin,smax))
ax[irow,icol].set_xlabel('%s (old)' % stat)
ax[irow,icol].set_ylabel('%s (new)' % stat)
ax[irow,icol].legend()

fig.savefig('compare_NEW_OLD_ADCP_performance.png')