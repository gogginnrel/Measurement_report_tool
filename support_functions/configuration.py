import pandas as pd
from matplotlib import pyplot as plt
import numpy as np
import os

class SOC_Sample:
    def __init__(self, sampleID):
        self.id = sampleID
        self.avgR = 0  # average SWV across all measurements of sample in file
        self.avgA = 0 # average sw absoprtance ""
        self.stdDev = 0 # standard deviation across sample measurements
        self.allA = [] # individual absorptance values for each measurement taken
        self.allR = [] # individual reflectance values for each measurement taken
        self.rawA = {}
        self.rawR = {}

    def extractData(self, inputFile):
        f = open(inputFile, 'r')
        lines = f.readlines()
        keys = []
        measCount = 1
        for idx, line in enumerate(lines):
            line = line.split()
            if 10 < idx < 18:
                keys.append(line[0])
            if idx > 19:
                self.allA.append(float(line[28]))
                count = 4
                self.rawR[measCount] = {}
                for key in keys:
                    self.rawR[measCount][key] = [float(line[count]), float(line[count+1]), float(line[count+2])] # total, diffuse, specular
                    count+=3
                measCount+=1
        self.avgA = np.average(self.allA)
        self.stdDev = np.std(self.allA)

class ET100_Sample:
    def __init__(self, sampleID):
        self.id = sampleID
        self.avg20 = 0  # average SWV across all measurements of sample in file
        self.avg60 = 0
        self.avgE = 0 # average sw absoprtance ""
        self.stdDev = 0 # standard deviation across sample measurements
        self.all20 = [] # individual absorptance values for each measurement taken
        self.all60 = [] # individual absorptance values for each measurement taken
        self.allE = [] # individual reflectance values for each measurement taken
        self.rawR = {}

    def extractData(self, inputFile):
        f = open(inputFile, 'r')
        lines = f.readlines()
        keys = []
        measCount = 1
        for idx, line in enumerate(lines[21:]):
            line = line.split()
            
            self.all20.append(float(line[19]))
            self.all60.append(float(line[20]))
            self.allE.append(float(line[21]))
            count = 4
            # self.rawR[measCount] = {}
            # for key in keys:
            #     self.rawR[measCount][key] = [float(line[count]), float(line[count+1]), float(line[count+2])] # total, diffuse, specular
            #     count+=3
            # measCount+=1
        self.avgE = np.average(self.allE)
        self.stdDev = np.std(self.allE)

def processLambdaData(sampleFile, controlFile, blankFile, standardFile, writeFile):
    controlFile = pd.read_csv(controlFile)
    blankFile = pd.read_csv(blankFile)
    astmWeights = pd.read_csv('refs/astmWeights.csv')
    standardSpectra = pd.read_csv(standardFile)

    # choose sample files

    rawSample = pd.read_csv(sampleFile)
    newFile = {}
    sampleName = 'A14_1'

    weights = list(astmWeights['Weight'])
    nm = astmWeights['nm']

    controls = list(controlFile[' %R'])
    blanks = list(blankFile[' %R'])
    standards = list(standardSpectra['%R'])
    samples = list(rawSample[' %R'])
    absoluteR = [(x-blanks[idx])/(controls[idx]-blanks[idx])*standards[idx]*100 for idx, x in enumerate(samples)]
    weightedR = [(x-blanks[idx])/(controls[idx]-blanks[idx])*standards[idx]*weights[idx] for idx, x in enumerate(samples)]

    newFile['Wavelength'] = nm
    newFile['Control'] = controls
    newFile['Blanks'] = blanks
    newFile['Standards'] = standards
    newFile['SampleData'] = samples
    newFile['AbsoluteR'] = absoluteR
    newFile['weightedR'] = weightedR


    swv = (np.sum(weightedR)-weightedR[0]/2-weightedR[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2)
    swAbsorp = 1-swv
    newFile['SWAbsorp'] = swAbsorp

    newDF = pd.DataFrame(newFile)
    newDF.to_csv(writeFile)


def socStats(fileInput, dataOut='R'):
    """
    Mean and standard deviation for a single file with sample solar-weighted reflectance or absorptance
    """
    socData = pd.read_csv(fileInput)

    meanA = 0
    stdDevA = 0
    allA = []
    return meanA, stdDevA, allA 

def socWavelength(fileInput, dataOut='R'):
    """
    Returns individual reflectance or absorptance measurements for distinct wavelength bands
    """
    refValue = 0
    wavelengthDict = {'band': refValue}
    return wavelengthDict

def fileConverter(inputDir):
    """
    Converts all .ems files into .txt files in directory
    """
    if len(os.listdir(inputDir))==0:
            print('No files present - have you taken measurements?')
    else:
        if not os.path.exists(inputDir/'txtFiles'):
                os.mkdir(inputDir/'txtFiles')
        else:
            print('Directory already exists, check contents for appropriate filetypes')
    for count, item in enumerate(os.listdir(inputDir)):
        if len(os.listdir(inputDir))==0:
            print('No files present - have you taken measurements?')
        pre, ext = os.path.splitext(item)
        if ext == '.ems':
            destination = inputDir/'txtFiles'/(pre + '.txt')
            os.replace(inputDir/item, destination)


"""
Plotting functions
"""
