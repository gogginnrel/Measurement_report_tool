from tkinter import Tk
from tkinter.filedialog import askdirectory, askopenfilename
import pathlib
import configuration as cf
import os
import pandas as pd
import numpy as np

rootPath = pathlib.Path("C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data")
rootDir = pathlib.Path(askdirectory(initialdir=rootPath, title='Select Parent Folder (i.e. Test1, gen1, ivanpah)'))
# intervals = ['0cyc', '10cyc', '50cyc', '100cyc', '200cyc', '300cyc'] #use these if analyzing tests 2-4
# intervals = ['0hr', '50hr', '100hr' , '250hr', '500hr', '1000hr', '1500hr', '2000hr', '2500hr', '3000hr']
intervals = os.listdir(rootDir)
intervals = sorted(os.listdir(rootDir), key = lambda x: int(x.split('c')[0]) if 'c' in x else int(x.split('h')[0]))
sampleDict = {}
outFileName = 'test.csv'
for interval in intervals:
    socDir = rootDir/interval/'SOC/txtFiles'
    if os.path.exists(socDir):
        sampleDict[interval] = {}
        for count, sampleFile in enumerate(os.listdir(socDir)):
            filePath = socDir/sampleFile
            # Step 1: load the file and get sample name
            new_ID = sampleFile.split('.')[0][:3]
            
            # Step 2: instantiate class for sample
            newSample = cf.SOC_Sample(new_ID)
            # Step 3: Populate class attributes
            newSample.extractData(filePath)
            # Step 4: Save sample class object in dicationry with associated sample name
            sampleDict[interval][new_ID] = newSample
""" Print out some statistics"""
avgAs = []
stdDevs = []

for key in sampleDict: # for time interval
    aOut = []
    devOut = []
    for key2 in sampleDict[key]:  # for sample
        # print(sampleDict[key][key2].avgA, sampleDict[key][key2].stdDev)
        aOut.append(sampleDict[key][key2].avgA*100)
        devOut.append(sampleDict[key][key2].stdDev*100)
    avgAs.append(aOut)
    stdDevs.append(devOut)
print(stdDevs)
popAvg = [np.average(x) for x in avgAs]
popStdDev = [np.std(x) for x in stdDevs]
print('Population averages', popAvg)
print('Population std devs', popStdDev)
"""Extract and plot things"""
import matplotlib.pyplot as plt

xLabels = [key for key in sampleDict.keys()]
x = list(range(len(xLabels)))
y = []
for key in sampleDict:
    ys = []
    for key2 in sampleDict[key]:
        ys.append(sampleDict[key][key2].avgA*100)
    y.append(ys)


for xe, ye, in zip(x, y):
    plt.scatter([xe]*len(ye), ye, c='black')

for idx, item in enumerate(y[-1]):
    yp = [x[idx] for x in y]
    plt.plot(x, yp, 'k--')

plt.title('Solar weighted absorptivity')
plt.xlabel('Measurement interval')
plt.ylabel('SOC-measured Absorptance')
plt.xticks(x, labels=xLabels, rotation=45)
# plt.ylim(95, 96)
plt.grid(True)

" Plot individual sample SWVs and standard deviations"

sampleLabels = [key for key in sampleDict[list(sampleDict.keys())[0]]]
x = list(range(len(xLabels)))
y = []
absorptivity = []
variance = []
for key in sampleDict:
    ys = []
    for key2 in sampleDict[key]:
        ys.append(sampleDict[key][key2].avgA*100)
    y.append(ys)

for idx, sample in enumerate(y[-1]):
    sampleAbs = []
    sampleDevs = []
    for idy, interval in enumerate(y):
        sampleAbs.append(interval[idx])
        sampleDevs.append(stdDevs[idy][idx])
    absorptivity.append(sampleAbs)
    variance.append(sampleDevs)

for idx, sample in enumerate(absorptivity):
    fig= plt.figure()
    plt.scatter(x, sample, c='black', marker='x')
    plt.grid(True)
    # plt.plot(x, sample, 'k--')
    errors = [x for x in variance[idx]]
    plt.errorbar(x, sample, yerr=errors, fmt='--', ecolor = 'red', color = 'black', capsize=5)
    plt.title(sampleLabels[idx])
    plt.xticks(x, labels=xLabels, rotation=45)
    plt.xlabel('Exposure time [hrs]')
    plt.ylabel('Solar-weighted absorptivity [%]')

"""Plot spectral reflectance degradation for a single sample"""
import numpy as np

xRange = list(range(7))

ys = [] # list of reflectance values at each interval for each sample

for interval in sampleDict:
    sampleR = []  # holds average band-dependent reflection for each sample at each interval
    for sample in sampleDict[interval]:
        reflectance = sampleDict[interval][sample].rawR
        totalRs = []
        for measurement in reflectance:
            x = []  # raw Rs for a single measurement
            for band in reflectance[measurement]:
                x.append(reflectance[measurement][band][0])
            totalRs.append(x)
        # pull nth member of each list and average
        avgRs = []  # this is a list of Rs for a single interval and a single sample
        for idx in range(len(totalRs[0])):
            bandList = [x[idx] for x in totalRs]
            avgRs.append(np.average(bandList))
        sampleR.append(avgRs)
    ys.append(sampleR)

# make each sample separate ys and plot
legendDat = intervals[:len(x)]
sampleYs = []
for x in range(len(ys[0])):
    sampleArray = []
    for y in ys:
        sampleArray.append(y[x])
    sampleYs.append(sampleArray)

# for each set in sampleYs, plot a thing
keys = []
for key in sampleDict:
    keys = [x for x in sampleDict[key]]
    break

for idx, y in enumerate(sampleYs):

    plt.figure()
    for spectrum in y:
        xs = range(len(spectrum))
        plt.plot(xs, spectrum)
        plt.grid(True)
        plt.legend(legendDat)
        plt.title(keys[idx])
