import numpy as np
import os
from statistics import stdev
from scipy import stats
import pandas as pd
import matplotlib.pyplot as plt
from itertools import cycle
from natsort import natsorted

# measurement classes

class ReflectanceData:
    def __init__(self, instrument):
        self.instrument = instrument
        if self.instrument == 'soc':
            self.raw = {}
            self.hemispherical_swv = {}
            self.specular_swv = {}
            self.summary_stats = {}
        
        if self.instrument == 'dns':
            self.raw = {}
            self.specularity = {}
            self.summary_stats = {}

        if self.instrument == 'lambda':
            self.spectrum = []
            self.raw = {}
            self.control = {}
            self.blank = {}
            self.processed = {}
            self.solarweighted = []
            self.summary_stats = {}

class measurement_SOC:  # reads a single measurement file
    def __init__(self, soc_txt_file):
        # self.sample_id = 0
        # self.hemi_swv = 0
        # self.spec_swv = 0
        # self.hemi_std = 0
        # self.spec_std = 0
        self.data_dict = ReflectanceData('soc')
        # swvHemisphere = {}
        # swvSpecular = {}
        # plotDat = {}
        f = open(soc_txt_file, 'r')
        lines = f.readlines()
        lines_out = [line.split() for line in lines]
        labLines = lines_out[11:18]
        labLines = lines[11:18]
        datBands = []
        for item in labLines:
            x = str.split(item, '\t')
            datBands.append(x[0])

        # Write header and calibration data to CSV
        data_lines = lines_out[20:]
        if not data_lines:
            print('Empty file: ', filename)
            data_lines = (0, 0, 0, 0)

        # Load reflectance data to structures
        self.samp_id = lines_out[6][2]
        samp_list = [[]]
        samp_num = 1
        samp_count = 0
        for idx, measurement in enumerate(data_lines):
            dictOut = {}
            datCols = measurement[4:25]
            datCols = [datCols[i:i + 3] for i in range(0, len(datCols), 3)]
            floatCols = []
            for dat in datCols:
                dat = [float(x) for x in dat]
                floatCols.append(dat)
            for idy, item in enumerate(datBands):
                dictOut[item] = floatCols[idy]
            self.data_dict.raw[idx] = dictOut

        # Remove outliers and calibration runs
        cleaned_dat = []
        bounds = [0.1, 2, 0.1, 2]
        for measurement in self.data_dict.raw:
            meas_check = self.data_dict.raw[measurement]
            checkSum = 0
            for band in datBands:
                if bounds[0] < meas_check[band][0] < bounds[1] and bounds[2] < meas_check[band][2] < bounds[3]:
                    checkSum += 1
            if checkSum == len(meas_check):
                cleaned_dat.append(measurement)
                checkSum = 0

        if len(cleaned_dat)==0:
            print('All measurements are garbage')
            return 0, 0, 0, 0
        # Do any manipulation (stats, etc) here
        samp_bands = []
        for measurement_number in cleaned_dat:
            measurement = self.data_dict.raw[measurement_number]
            if len(measurement) == 0:
                print('Wait here')
            # sampID = dat[0].samp_id
            bandAvg = {}
            for band in datBands:  # at each spectral band
                tot = []
                diff = []
                spec = []
                for samp in dat:  # for each sample
                    tot.append(measurement[band][0]*100)
                    diff.append(measurement[band][1]*100)
                    spec.append(measurement[band][2]*100)
                bandAvg[band] = [np.average(tot), np.average(diff), np.average(spec)]
            samp_bands.append(bandAvg)
            self.plotDat = bandAvg
            # SWV Calculation
            SOC_factors = [65.05092007,	57.28929625, 46.99887625, 13.5075151, 108.8207613, 114.1912488, 81.77939317, 414.2228543]

            # Calculate SWV arrays for each sample
            for measurement_number in cleaned_dat:  # for each set
                measurement = self.data_dict.raw[measurement_number]
                hemispherical_data = [measurement[key][0] for key in measurement]
                specular_data = [measurement[key][2] for key in measurement]
                hemispherical_factor = (hemispherical_data[0]*SOC_factors[0])/2 + sum([hemispherical_data[x]*SOC_factors[x] for x in range(1,6)]) + (hemispherical_data[6]*SOC_factors[6])/2
                specular_factor = (specular_data[0]*SOC_factors[0])/2 + sum([specular_data[x]*SOC_factors[x] for x in range(1,6)]) + (specular_data[6]*SOC_factors[6])/2
                self.data_dict.hemispherical_swv[measurement_number] = hemispherical_factor/SOC_factors[-1]*100
                self.data_dict.specular_swv[measurement_number] = specular_factor/SOC_factors[-1]*100

    def summary_stats(self, printFlag = 0):
        average_hemispherical = np.average(list(self.data_dict.hemispherical_swv.values()))
        average_specular = np.average(list(self.data_dict.specular_swv.values()))
        semHemi = stdev(list(self.data_dict.hemispherical_swv.values()))  # stats.sem()
        semSpec = stdev(list(self.data_dict.specular_swv.values()))  # stats.sem()
        countHemi = len(list(self.data_dict.hemispherical_swv.values()))
        countSpec = len(list(self.data_dict.specular_swv.values()))
        dfHemi = countHemi-1
        dfSpec = countSpec-1
        alpha = .025
        cvHemi = stats.t.ppf(1.0 - alpha, dfHemi)
        cvSpec = stats.t.ppf(1.0-alpha, dfSpec)
        # semHemiCheck = np.std(hemi)/math.sqrt(countHemi)
        # print('Check it', semHemiCheck, semHemi)
        hemi_dict = {'avg': average_hemispherical, 'std_error': semHemi, 'num_samp': countHemi, 'uncertainty': semHemi*cvHemi}
        spec_dict = {'avg': average_specular, 'std_error': semSpec, 'num_samp': countSpec, 'uncertainty': semSpec*cvSpec}
        self.data_dict.summary_stats['hemispherical'] = hemi_dict
        self.data_dict.summary_stats['specular'] = spec_dict
        # hemiStats.append([avgHemi, semHemi, countHemi, semHemi*cvHemi])
        # specStats.append([avgSpec, semSpec, countSpec, semSpec*cvSpec])
        if printFlag:
            print('Stats', semHemi*cvHemi, semSpec*cvSpec)
            print('Sample ID: ', key)
            print('Number of samples: ', len(hemi))
            print('Hemispherical Solar Weighted Value: ', avgHemi, '+/-', semHemi*cvHemi)
            print('Hemi spread: ', max(hemi)-min(hemi))
            print('Hemi SE: ', semHemi)
            print('Specular Solar Weighted Value :', avgSpec, '+/-', semSpec*cvSpec)
            print('Specular spread: ', max(spec)-min(spec))
            print('Specular SE: ', semSpec)
    def soc_plots(self):
        x = 0


class measurement_ET100:
    def __init__(self, et100_txt_file):
        self.populate = 0

class measurement_Lambda1050:
    def __init__(self, sample_dir, lambda_standard_file, lambda_spectrum):
        self.data_dict = ReflectanceData('lambda')
        sample_files = []
        for file in os.listdir(sample_dir):
            if 'deg' in file:
                degFile = pd.read_csv(sample_dir/file)
                sample_files.append(list(degFile[' %T']))
            elif 'G04009' in file:
                baselineFile = pd.read_csv(sample_dir/file)
                self.data_dict.baseline = list(baselineFile[' %T'])
            elif 'Zeroline' in file:
                zerolineFile = pd.read_csv(sample_dir/file)
                self.data_dict.zeroline = list(zerolineFile[' %T'])
                
                
        current_dir = os.getcwd()
        astmWeights = pd.read_csv(current_dir + "/refs/astmWeights.csv")
        standardSpectra = pd.read_excel(lambda_standard_file, sheet_name=lambda_spectrum, header=None )

        standards = list(standardSpectra.iloc[:,1]) 
        weights = list(astmWeights['Weight'])
      
        #blank = zeroline?
        #control = baseline?

        self.spectrum = list(astmWeights['nm'])
        
        for sample in sample_files:
            self.data_dict.processed = [(x-self.data_dict.zeroline[idx])/(self.data_dict.baseline[idx]-self.data_dict.zeroline[idx])*standards[idx]*100 for idx, x in enumerate(sample)]
            weightedR = [(x-self.data_dict.zeroline[idx])/(self.data_dict.baseline[idx]-self.data_dict.zeroline[idx])*standards[idx]*weights[idx] for idx, x in enumerate(sample)]
            solarweight = (np.sum(weightedR)-weightedR[0]/2-weightedR[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2)
            self.data_dict.solarweighted.append(solarweight)


        # for data in data_files:
        #     weighted_measurements = np.multiply(data, standards)
        #     weighted_measurements = np.multiply(weighted_measurements, weights)
        #     swv = (np.sum(weighted_measurements)-weighted_measurements[0]/2-weighted_measurements[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2)
        #     self.data_dict.solarweighted.append(swv)


        #self.data_dict.hemispherical_swv = (np.sum(weightedR)-weightedR[0]/2-weightedR[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2)
        # swAbsorp = 1-self.data_dict.solarweighted

    def summary_stats(self, printFlag = 0):
        average_hemispherical = np.average(list(self.data_dict.solarweighted))
        semHemi = stdev(list(self.data_dict.solarweighted))  # stats.sem()
        countHemi = len(list(self.data_dict.solarweighted))
        dfHemi = countHemi-1
        # dfSpec = countSpec-1
        alpha = .025
        cvHemi = stats.t.ppf(1.0 - alpha, dfHemi)
        # cvSpec = stats.t.ppf(1.0-alpha, dfSpec)
        # semHemiCheck = np.std(hemi)/math.sqrt(countHemi)
        # print('Check it', semHemiCheck, semHemi)
        hemi_dict = {'avg': average_hemispherical, 'std_error': semHemi, 'num_samp': countHemi, 'uncertainty': semHemi*cvHemi}
        # spec_dict = {'avg': average_specular, 'std_error': semSpec, 'num_samp': countSpec, 'uncertainty': semSpec*cvSpec}
        self.data_dict.summary_stats['hemispherical'] = hemi_dict
        # hemiStats.append([avgHemi, semHemi, countHemi, semHemi*cvHemi])
        # specStats.append([avgSpec, semSpec, countSpec, semSpec*cvSpec])
        if printFlag:
            print('Stats', semHemi*cvHemi, semSpec*cvSpec)
            print('Sample ID: ', key)
            print('Number of samples: ', len(hemi))
            print('Hemispherical Solar Weighted Value: ', avgHemi, '+/-', semHemi*cvHemi)
            print('Hemi spread: ', max(hemi)-min(hemi))
            print('Hemi SE: ', semHemi)

class measurement_DNS:
    def __init__(self, dns_csv_file):
        self.populate = 0
        self.data_dict = ReflectanceData('dns')
        dnsBook = pd.read_excel(dns_csv_file )
        keys = list(dnsBook.keys())
        mrad7 = [x[2] for x in dnsBook.values[1:]]
        mrad15 = [x[3] for x in dnsBook.values[1:]]
        mrad25 = [x[4] for x in dnsBook.values[1:]]
        mrad46 = [x[5] for x in dnsBook.values[1:]]
        self.data_dict.raw = {'mrad7': mrad7, 'mrad15': mrad15, 'mrad25': mrad25, 'mrad46': mrad46}
        # mean and uncertainty
     
    def summary_stats(self):

        mrad7Mean = np.average(self.data_dict.raw['mrad7'])
        mrad15Mean = np.average(self.data_dict.raw['mrad15'])
        mrad25Mean = np.average(self.data_dict.raw['mrad25'])
        mrad46Mean = np.average(self.data_dict.raw['mrad46'])



        mrad25SEM = stdev(self.data_dict.raw['mrad25'])
        df = len(self.data_dict.raw['mrad25']) - 1
        alpha = 0.025
        cv = stats.t.ppf(1.0 - alpha, df)
        uncertainty = mrad25SEM * cv
        # RMS under construction - use matlab for now
        # datStatistics[entry] = [mrad25Mean, uncertainty, mrad7Mean, mrad15Mean, mrad46Mean]
        # datArray[entry] = [mrad46, mrad25, mrad15, mrad7]
        self.data_dict.summary_stats= {'mrad25mean': mrad25Mean, 'mrad25stderr': mrad25SEM,'uncertainty': uncertainty, 'mrad7mean': mrad7Mean, 'mrad15mean': mrad15Mean, 'mrad46mean': mrad46Mean}

    def get_specularity(self):
        aperture = np.array([46, 25, 15, 7])/2
        allSigma = []
        for idx, item in enumerate(dnsArray):
            datArray = dnsArray[item]
            sigmaArray = []
            for idy, rhoIn in enumerate(datArray[0]):
                rhoIn = [x[idy] for x in datArray]
                rhoIn = np.array(rhoIn)/100
                sigma = opt.minimize_scalar(self.gaussOutSingle, bounds=(0, 10*max(aperture)), method='bounded', args=(rhoIn, aperture))
                sigmaArray.append(sigma.x)
            allSigma.append(sigmaArray)
        sigma_error = stats.sem(sigma)
        df = len(sigma) - 1
        alpha = 0.025
        cv = stats.t.ppf(1.0 - alpha, df)
        uncertainty = sigma_error * cv
        rmsArray = [x ** 2 for x in sigma]
        rms = math.sqrt(1 / len(sigma) * sum(rmsArray))
        self.data_dict.specularity = {'RMS': rms, 'uncertainty': uncertainty}

    def gaussOutSingle(sigma, rhoIn, aperture):
        rhoGauss = max(rhoIn) * (1 - np.exp(-(aperture/(math.sqrt(2)*sigma))**2))
        rsd = np.linalg.norm(rhoGauss-rhoIn)
        return rsd

class measurement_pFlex:
    def __init__(self, soc_txt_file):
        self.populate = 0

class ReportData:
    def __init__(self, data_directory):
        self.soc_flag = self.dns_flag = self.lambda_flag = self.photo_flag = 1
        self.data_directory = data_directory
        self.soc_directory = data_directory/'soc'
        if not os.path.isdir(self.soc_directory) or not os.listdir(self.soc_directory):
            self.soc_flag = 0
        self.dns_directory = data_directory/'dns'
        if not os.path.isdir(self.dns_directory) or not os.listdir(self.dns_directory):
            self.dns_flag = 0
        self.lambda_directory = data_directory/'lambda1050'
        if not os.path.isdir(self.lambda_directory) or not os.listdir(self.lambda_directory):
            self.lambda_flag = 0
        self.photo_directory = data_directory/'photos'
        if not os.path.isdir(self.photo_directory) or not os.listdir(self.photo_directory):
            self.photo_flag = 0

        self.sample_dict = {}
        self.fileConverter()
        
    def fileConverter(self):
        """
        Converts all .ems files into .txt files in directory
        """
        if len(os.listdir(self.soc_directory))==0:
                print('No files present - have you taken measurements?')
        else:
            if not os.path.exists(self.soc_directory/'txtFiles'):
                    os.mkdir(self.soc_directory/'txtFiles')
            else:
                print('Directory already exists, check contents for appropriate filetypes')
        for count, item in enumerate(os.listdir(self.soc_directory)):
            if len(os.listdir(self.soc_directory))==0:
                print('No files present - have you taken measurements?')
            pre, ext = os.path.splitext(item)
            if ext == '.ems':
                destination = self.soc_directory/'txtFiles'/(pre + '.txt')
                os.replace(self.soc_directory/item, destination)
        self.soc_directory = self.soc_directory/'txtFiles'

    def extract_available_data(self, lambda_standard_file, lambda_spectrum):
        if self.soc_flag:
            # soc_data = {}
            for sample_file in natsorted(os.listdir(self.soc_directory)):
                sample_id = sample_file.split('.')[0]
                soc_sample_data = measurement_SOC(self.soc_directory/sample_file)
                soc_sample_data.summary_stats()
                # soc_data[sample_id] = soc_sample_data
                if sample_id not in self.sample_dict.keys():
                    self.sample_dict[sample_id] = {}
                self.sample_dict[sample_id]['soc_data'] = soc_sample_data 
        if self.dns_flag:
            # dns_data = {}
            for sample_file in natsorted(os.listdir(self.dns_directory)):
                sample_id = sample_file.split('.')[0]
                dns_sample_data = measurement_DNS(self.dns_directory/sample_file)
                dns_sample_data.summary_stats()
                # dns_data[sample_id] = dns_sample_data
                if sample_id not in self.sample_dict.keys():
                    self.sample_dict[sample_id] = {}
                self.sample_dict[sample_id]['dns_data'] = dns_sample_data
        if self.lambda_flag:
            lambda_data = {}
            for sample_dir in natsorted(os.listdir(self.lambda_directory)):
                sample_id = sample_dir
                lambda_sample_data = measurement_Lambda1050(self.lambda_directory/sample_dir, lambda_standard_file, lambda_spectrum)
                lambda_sample_data.summary_stats()
                if sample_id not in self.sample_dict.keys():
                    self.sample_dict[sample_id] = {}
                self.sample_dict[sample_id]['lambda_data'] = lambda_sample_data
        

    def report_plots(self): #soc_flag = 1, dns_flag = 1, lambda_flag = 1):
        for sample in self.sample_dict:
            sample_data = self.sample_dict[sample]
            title_str = sample
            if self.soc_flag and self.dns_flag and self.lambda_flag:
                bands = [(335+380)/2, (400+540)/2, (480+600)/2, (590+720)/2, (700+1100)/2, (1000+1700)/2, (1700+2500)/2]
                legend_dat = ['Lambda stuff', 'SocHemi', 'SocSpec', 'Dns1', 'Dns2', 'Dns3']
                dnsY = [sample_data['dns_data'].data_dict.summary_stats['mrad7mean'], sample_data['dns_data'].data_dict.summary_stats['mrad15mean'], sample_data['dns_data'].data_dict.summary_stats['mrad25mean'], sample_data['dns_data'].data_dict.summary_stats['mrad46mean']]
                dnsX = []
                dnsLabels = ['7 mrad', '15 mrad', '25 mrad', '46 mrad']
                dnsColors = ['red', 'green', 'blue', 'black']
                for item in dnsY:
                    dnsX.append(660)

                # labels.insert(0, '0')
                fig, ax = plt.subplots()
                # labels = list(lamda.keys())
                # labels.insert(0, '0')
                plt.plot(sample_data['lambda_data'].spectrum, sample_data['lambda_data'].data_dict.processed, color='blue', label='L1050 Reflectance')
                # ax.annotate('Lamda 1050 Spectral Data', xy=(list(lamda.keys())[0], list(lamda.values())[0]), xytext=(list(
                # lamda.keys())[0]+100, list(lamda.values())[0]), arrowprops=dict(arrowstyle="->", connectionstyle="angle3,
                # angleA=0,angleB=-90")) ax.set_xticklabels(labels) plt.xticks(rotation=45)
                plt.xlabel('Wavelength band [nm]')
                plt.ylabel('Mean % Reflectance')
                soc_hemispherical = [sample_data['soc_data'].plotDat[key][0] for key in sample_data['soc_data'].plotDat]
                soc_specular = [sample_data['soc_data'].plotDat[key][2] for key in sample_data['soc_data'].plotDat]
                plt.scatter(bands, soc_hemispherical, marker='x', color='green', label='SOC Hemispherical Reflectance')
                # ax.annotate('SOC hemispherical reflectance', xy=(bands[0], socHemi[0]), xytext=(bands[0]+300, socHemi[0]-25),
                #             arrowprops=dict(arrowstyle="->",
                #                             connectionstyle="angle3,angleA=0,angleB=-90"))
                plt.scatter(bands, soc_specular, marker='x', color='red', label='SOC Specular Reflectance')
                # ax.annotate('SOC specular reflectance', xy=(bands[0], socSpec[0]), xytext=(bands[0] + 250, socSpec[0] - 35),
                #             arrowprops=dict(arrowstyle="->",
                #                             connectionstyle="angle3,angleA=0,angleB=-90"))
                plt.plot(bands, soc_hemispherical, linestyle=':', color='green')
                plt.plot(bands, soc_specular, linestyle=':', color='red')
                markers = cycle(['o', '^', 's'])
                for idx, pt in enumerate(dnsY):
                    plt.scatter(dnsX[idx], pt, marker=next(markers), color=dnsColors[idx], label=dnsLabels[idx])
                    # ax.annotate(dnsLabels[idx], xy=(dnsY[idx], dns[idx]), xytext=(dnsY[idx] + 500, dns[idx] - 5*(idx+1)),
                    #             arrowprops=dict(arrowstyle="->",
                    #                             connectionstyle="angle3,angleA=0,angleB=-90"))
                # ax.set_xticklabels(labels)
                plt.xticks(rotation=45)
                plt.xlabel('Wavelength band [nm]')
                plt.ylabel('Mean % Reflectance')
                plt.legend()
                plt.grid(True)
                fig.suptitle(title_str)
                plt.tight_layout()
                plt.savefig(self.data_directory/(sample + '.png'))
    




