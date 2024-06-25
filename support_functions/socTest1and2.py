from tkinter import Tk
from tkinter.filedialog import askdirectory, askopenfilename
import pathlib
import configuration as cf
import os
import pandas as pd

rootPath = pathlib.Path("C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data")
rootDir = pathlib.Path(askdirectory(initialdir=rootPath, title='Select Parent Folder (i.e. Test1, gen1, ivanpah)'))
intervals = ['0hr', '50hr', '500hr', '1000hr', '1500hr', '2000hr', '2500hr', '3000hr']
sampleDict = {}
outFileName = 'test.csv'

for interval in intervals:
    socDir = rootDir/interval/'SOC/txtFiles'
    if os.path.exists(socDir):
        for count, sampleFile in enumerate(os.listdir(socDir)):
            filePath = socDir/sampleFile
            # Step 1: load the file and get sample name
            new_ID = sampleFile.split('.')[0][:3]
            if new_ID not in sampleDict.keys():
                sampleDict[new_ID] = {} 
                # Step 2: instantiate class for sample
            newSample = cf.SOC_Sample(new_ID)
            # Step 3: Populate class attributes
            newSample.extractData(filePath)
            # Step 4: Save sample class object in dicationry with associated sample name
            sampleDict[new_ID][interval] = newSample

dataFrame = pd.DataFrame(sampleDict)
dataFrame.to_csv(rootDir/'Analysis'/outFileName)
print('Dictionary Created')