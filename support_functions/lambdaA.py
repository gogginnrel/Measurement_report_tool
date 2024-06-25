# Script to calculate solar-weighted absorptance and plot L1050 results
import pandas as pd
from matplotlib import pyplot as plt
import numpy as np

# load files
# rootPath = 'C:/Users/tfarrell/Documents/Projects/HPC/testData/Test_3_ComboModes1/Initial/L1050/Ashalim/csv/'
rootPath = 'D:/BrightSource HPC/L1050/Test2/Gen1/BSE_Lifetime_v2 Wednesday, November 16, 2022 1_06 PM Mountain Standard Time/'
outPath = 'C:/Users/tfarrell/Documents/Projects/HPC/testData/Test_3_ComboModes1/Initial/L1050/figs/'
controlFile = pd.read_csv(rootPath + 'Sample54.Control.Raw.csv')
blankFile = pd.read_csv(rootPath + 'Sample55.Blank.Raw.csv')
astmWeights = pd.read_csv('refs/astmWeights.csv')
standardSpectra = pd.read_csv('refs/srs02010_setB.csv')

# choose sample files

rawSample = pd.read_csv(rootPath + 'Sample56.Sample.Raw.csv')
newFile = {}
sampleName = 'A7-1.png'

weights = list(astmWeights['Weight'])
nm = astmWeights['nm']

controls = list(controlFile[' %R'])
blanks = list(blankFile[' %R'])
standards = list(standardSpectra['%R'])
samples = list(rawSample[' %R'])
absoluteR = [(x-blanks[idx])/(controls[idx]-blanks[idx])*standards[idx]*100 for idx, x in enumerate(samples)]
weightedR = [(x-blanks[idx])/(controls[idx]-blanks[idx])*standards[idx]*weights[idx] for idx, x in enumerate(samples)]

num = np.sum(weightedR)
swv = (np.sum(weightedR)-weightedR[0]/2-weightedR[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2)
swAbsorp = 1-swv
print(swAbsorp*100)

fig = plt.figure()
plt.plot(nm, absoluteR)
plt.xlabel('Wavelength [nm]')
plt.ylabel('Reflectance')
plt.title('Absolute reflectance ' + sampleName)
plt.grid(True)
plt.show()

# plt.savefig(outPath + sampleName)