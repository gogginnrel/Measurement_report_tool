import numpy as np
import math
import os
import sys
from statistics import stdev
from scipy import stats, signal
import pandas as pd
import matplotlib.pyplot as plt
from itertools import cycle
from natsort import natsorted
from scipy.optimize import minimize_scalar
from scipy.optimize import curve_fit
from rapidfuzz import process
import copy
# measurement classes

class ReflectanceData:
    def __init__(self, instrument):
        self.instrument = instrument
        if self.instrument == 'soc':
            self.raw = {}
            self.hemispherical_swv = {}
            self.specular_swv = {}
            self.diffuse_swv={}
            self.summary_stats = {}
            self.columns = {}
            self.bandaverage = {}
            self.specbands=None
            self.correction={}
        if self.instrument == 'dns':
            self.raw = {}
            self.specularity = {}
            self.summary_stats = {}
            self.non_zero_ap=[4.6/2,7/2,15/2,25/2,46/2] # added this divide by 2 part
            self.dns_data=[]
            self.sigma= None
            self.sigma2=None
            self.fit_sig=None
            self.fit_unc=None
            self.sigma_arr=[]
            self.rho_arr=[]
            self.spots= []

        if self.instrument == 'lambda':
            self.spectrum = []
            self.raw = {}
            self.control = {}
            self.blank = {}
            self.processed = {}
            self.solarweighted = []
            self.summary_stats = {}
            self.averaged_deg= None
            self.all_degs=[]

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
        self.data_dict.specbands= datBands
        # Write header and calibration data to CSV
        data_lines = lines_out[20:]



        # Load reflectance data to structures
        self.samp_id = lines_out[6][2]
        samp_list = [[]]
        samp_num = 1
        samp_count = 0
        for idx, measurement in enumerate(data_lines):
            if idx==3 or idx==4 or idx==5: #-------------------------- added due to update when SOC sent away
                continue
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
        cleaned_dat = [] # this is not cleaned dat this is just the indices which represent cleaned measurement runs
        bounds = [0.01, 2, 0.01, 2]
        for measurement in self.data_dict.raw:
            meas_check = self.data_dict.raw[measurement]
            checkSum = 0
            for band in datBands:
                if bounds[0] < meas_check[band][0] < bounds[1] and bounds[2] < meas_check[band][2] < bounds[3]:
                    checkSum += 1
            if checkSum == len(meas_check):
                cleaned_dat.append(measurement)
                checkSum = 0

        # Initialize `columns` dictionary
        for band in datBands:
            self.data_dict.columns[band] = {'tot': [], 'diff': [], 'spec': []}

        # Populate `columns` with data
        for measurement_number in cleaned_dat:
            measurement = self.data_dict.raw[measurement_number]
            for band in datBands:
                self.data_dict.columns[band]['tot'].append(measurement[band][0] * 100)
                self.data_dict.columns[band]['diff'].append(measurement[band][1] * 100)
                self.data_dict.columns[band]['spec'].append(measurement[band][2] * 100)
                

        # Compute averages and populate `bandaverage`
        for band in datBands:
            self.data_dict.bandaverage[band] = {}
            self.data_dict.bandaverage[band]['totav'] = np.mean(self.data_dict.columns[band]['tot'])
            self.data_dict.bandaverage[band]['diffav'] = np.mean(self.data_dict.columns[band]['diff'])
            self.data_dict.bandaverage[band]['specav'] = np.mean(self.data_dict.columns[band]['spec'])
        #--------------------------------------------------------------------- applying correction 
        new_rho=[78.91,87.29,88.95,90.41,91.82,93.41,92.82] # new calibration
        old_rho=[98.8,98.8,98.8,98.8,98.4,98.1,95.6] # old calibration
        factor = {}#[b / a for a, b in zip(new_rho, old_rho)] # calibration factor
        for i,band in enumerate(datBands):
            factor[band]= new_rho[i]/old_rho[i] #old_rho[i]/new_rho[i]
        #tot_arr=[self.data_dict.bandaverage[band]['totav'] for band in self.data_dict.specbands]
        for band in datBands:
            self.data_dict.correction[band]={}
            self.data_dict.correction[band]['tot_cor']= self.data_dict.bandaverage[band]['totav']*factor[band]
        #________________________________________________________________________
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
        SOC_factors = [65.05092007,	57.28929625, 46.99887625, 13.5075151, 108.8207613, 114.1912488, 81.77939317, 414.2228543] # moved all of this code below out of the above loop, the last number is the denominator in the SWV equation in the sample report

        # Calculate SWV arrays for each sample
        for measurement_number in cleaned_dat:  # for each set
            measurement = self.data_dict.raw[measurement_number]
            hemispherical_data = [measurement[key][0] for key in measurement] # takes the hemispherical data from each band
            specular_data = [measurement[key][2] for key in measurement] # takes the specular data from each band
            diffuse_data = [measurement[key][1] for key in measurement]
            hemispherical_factor = (hemispherical_data[0]*SOC_factors[0])/2 + sum([hemispherical_data[x]*SOC_factors[x] for x in range(1,6)]) + (hemispherical_data[6]*SOC_factors[6])/2
            specular_factor = (specular_data[0]*SOC_factors[0])/2 + sum([specular_data[x]*SOC_factors[x] for x in range(1,6)]) + (specular_data[6]*SOC_factors[6])/2
            diffuse_factor = (diffuse_data[0]*SOC_factors[0])/2 + sum([diffuse_data[x]*SOC_factors[x] for x in range(1,6)]) + (diffuse_data[6]*SOC_factors[6])/2
            self.data_dict.hemispherical_swv[measurement_number] = hemispherical_factor/SOC_factors[-1]*100
            self.data_dict.specular_swv[measurement_number] = specular_factor/SOC_factors[-1]*100
            self.data_dict.diffuse_swv[measurement_number]= diffuse_factor/SOC_factors[-1]*100

    def summary_stats(self, printFlag = 0):
        average_hemispherical = np.average(list(self.data_dict.hemispherical_swv.values()))
        average_specular = np.average(list(self.data_dict.specular_swv.values()))
        average_diffuse = np.average(list(self.data_dict.diffuse_swv.values()))
        semDiff = stats.sem(list(self.data_dict.diffuse_swv.values()))
        semHemi = stats.sem(list(self.data_dict.hemispherical_swv.values()))  # stats.sem()
        semSpec = stdev(list(self.data_dict.specular_swv.values()))  # stats.sem()
        countHemi = len(list(self.data_dict.hemispherical_swv.values()))
        countSpec = len(list(self.data_dict.specular_swv.values()))
        countDiff= len(list(self.data_dict.diffuse_swv.values()))
        dfHemi = countHemi-1
        dfSpec = countSpec-1
        dfDiff = countDiff-1
        alpha = .025
        cvHemi = stats.t.ppf(1.0 - alpha, dfHemi)
        cvSpec = stats.t.ppf(1.0-alpha, dfSpec)
        cvDiff = stats.t.ppf(1.0-alpha, dfDiff)
        # semHemiCheck = np.std(hemi)/math.sqrt(countHemi)
        # print('Check it', semHemiCheck, semHemi)
        hemi_dict = {'avg': average_hemispherical, 'std_error': semHemi, 'num_samp': countHemi, 'uncertainty': semHemi*cvHemi}
        spec_dict = {'avg': average_specular, 'std_error': semSpec, 'num_samp': countSpec, 'uncertainty': semSpec*cvSpec}
        diff_dict = {'avg': average_diffuse, 'std_error': semDiff, 'num_samp': countDiff, 'uncertainty': semDiff*cvDiff}
        self.data_dict.summary_stats['hemispherical'] = hemi_dict
        self.data_dict.summary_stats['specular'] = spec_dict
        self.data_dict.summary_stats['diffuse']= diff_dict
        self.bruh = 0


class measurement_ET100:
    def __init__(self, et100_txt_file):
        self.populate = 0

class measurement_Lambda1050:
    def __init__(self, sample_dir, lambda_standard_file, lambda_spectrum): # arguements are the sample file, the file with standards, and the drop own for which standard to choose
        def get_relative_path(relative_path):
            """ Get absolute path to a resource, works in both script and PyInstaller .exe """
            if getattr(sys, 'frozen', False):
                # If running as an executable
                print('.exe is being used')
                base_path = os.path.dirname(sys.executable)
                print(os.path.join(base_path, relative_path), 'this is the path sent to .readcsv')
                return os.path.join(base_path, relative_path)
            else:
                # If running as a script
                base_path = os.path.dirname(os.path.abspath(__file__))
                return os.path.join(base_path, relative_path)
            
        self.data_dict = ReflectanceData('lambda')
        sample_files = {}
        for file in os.listdir(sample_dir):
            if 'deg' in file:
                degFile = pd.read_csv(sample_dir/file)
                #sample_files.append(list(degFile[' %T'])) # this could cause problems if other modes are chosen  _change
                sample_files[file] = list(degFile[' %T']) # only expects %T data
            elif 'Baseline' in file: # this line rename moment 'baseline'
                baselineFile = pd.read_csv(sample_dir/file)
                self.data_dict.baseline = list(baselineFile[' %T'])
            elif 'Zeroline' in file:
                zerolineFile = pd.read_csv(sample_dir/file)
                self.data_dict.zeroline = list(zerolineFile[' %T'])
                
        # look at most recent chat GPT stuff
        current_dir = os.getcwd()
        astmWeights = pd.read_csv(get_relative_path("refs/astmWeights.csv"))
        standardSpectra = pd.read_excel(lambda_standard_file, sheet_name=lambda_spectrum, header=None) 

        weights = list(astmWeights['Weight'])
        
        standards = list(standardSpectra.iloc[:,1])
        
        filter=False

        self.spectrum = list(astmWeights['nm']) # may need to change this to depend on one of the function inputs instead of just one file
        

        def process_function_data(data, keep_ratio):
            """
            Perform FFT on the data, keep only the lowest frequency modes, and reconstruct the signal.

            Parameters:
            data (array-like): Input signal to be filtered.
            keep_ratio (float): The fraction of lowest frequencies to keep (default is 10%).

            Returns:
            np.ndarray: The filtered signal.
            """
            # Compute FFT of the data
            fft_coeffs = np.fft.fft(data)
            
            # Compute the number of frequency components to keep
            n = len(fft_coeffs)
            keep_n = int(n * keep_ratio)  # Keep the lowest 10% of frequencies
            
            # Create a mask that keeps only the lowest frequencies
            mask = np.zeros(n, dtype=bool)
            mask[:keep_n] = True  # Keep the first `keep_n` low-frequency components
            mask[-keep_n:] = True  # Keep symmetric high-frequency components for real signals
            
            # Apply the mask
            filtered_fft = fft_coeffs * mask

            # Perform inverse FFT to reconstruct the filtered signal
            filtered_signal = np.fft.ifft(filtered_fft).real  # Take real part to avoid numerical artifacts

            return filtered_signal



        for sample in sample_files: # iterates over all of the deg filies
            self.data_dict.processed[sample] = [(x-self.data_dict.zeroline[idx])/(self.data_dict.baseline[idx]-self.data_dict.zeroline[idx])*standards[idx] for idx, x in enumerate(sample_files[sample])] # cast as a list whereas before it wasa dictionary made this not multiplied by 100
            weightedR = [(x-self.data_dict.zeroline[idx])/(self.data_dict.baseline[idx]-self.data_dict.zeroline[idx])*standards[idx]*weights[idx] for idx, x in enumerate(sample_files[sample])] #sample-> sample_files[sample]
            
            if filter==True:
                self.data_dict.processed[sample]=process_function_data(self.data_dict.processed[sample], .02)
                weightedR=process_function_data(weightedR, .02)
            
            solarweight = (np.sum(weightedR)-weightedR[0]/2-weightedR[-1]/2)/(np.sum(weights)-weights[0]/2-weights[-1]/2) #this is the solar weighted reflectance
            self.data_dict.solarweighted.append(solarweight)
            self.data_dict.all_degs.append(self.data_dict.processed[sample])
        self.data_dict.averaged_deg=np.average(self.data_dict.all_degs,axis=0)






    def summary_stats(self, printFlag = 0):
        average_hemispherical = np.average(list(self.data_dict.solarweighted))
        semHemi = stats.sem(list(self.data_dict.solarweighted))  # stats.sem()
        countHemi = len(list(self.data_dict.solarweighted))
        dfHemi = countHemi-1
        
        alpha = .025
        cvHemi = stats.t.ppf(1.0 - alpha, dfHemi)

        hemi_dict = {'avg': average_hemispherical, 'std_error': semHemi, 'num_samp': countHemi, 'uncertainty': semHemi*cvHemi}
        
        self.data_dict.summary_stats['hemispherical'] = hemi_dict
        


class measurement_DNS:
    def __init__(self, dns_csv_file):
        self.populate = 0
        self.data_dict = ReflectanceData('dns')
        dnsBook = pd.read_excel(dns_csv_file)
        keys = list(dnsBook.keys())
        mrad4 = [x[2] for x in dnsBook.values[1:]]# this is the 4.6 aperture. x is one of the rows .values removes column labels so row 1 ([1:]) is the first row of data
        mrad7 = [x[3] for x in dnsBook.values[1:]] 
        mrad15 = [x[4] for x in dnsBook.values[1:]]
        mrad25 = [x[5] for x in dnsBook.values[1:]]
        mrad46 = [x[6] for x in dnsBook.values[1:]]
        
        self.data_dict.raw = {'mrad4.6':mrad4, 'mrad7': mrad7, 'mrad15': mrad15, 'mrad25': mrad25, 'mrad46': mrad46} # puts these things in a dictionary

        for key in self.data_dict.raw:
            self.data_dict.raw[key] = [i for i in self.data_dict.raw[key] if isinstance(i, (int, float)) and not math.isnan(i)] # replaces each array in .raw with itself if elements are both an int or float and is not a NaN. Zeros not yet cleaned.

        # .raw is a dictionary, each element is an array of data for a given aperture. 
        # dns_list and cleaned_dns list is a list of lists where each inner list is a data at one spot on the mirror, with different apertures
        dns_list = dnsBook.iloc[1:, 2:7].values.tolist()# iloc is integer location, so from row 1 onward, column 2 up to 7. so inculding 2 and 6. .values then removes the column headers

        # Remove zeros and non-numeric values
        cleaned_dns_list = []
        for row in dns_list: # this cleans everything at once. has to be non zero, not a NaN, and has to be int of float  # think this has some problems, how to assign to an aperture
            cleaned_row = [i for i in row if isinstance(i, (int, float)) and not math.isnan(i) and i != 0]
            cleaned_dns_list.append(cleaned_row)
        
        cleaned_dns_list=[i for i in cleaned_dns_list if len(i)>0] #removes empty rows

        self.data_dict.spots = cleaned_dns_list # .spots gets mixed with non_zero_ap later which is cleaned differently
        # mean and uncertainty 
    
    def summary_stats(self):
        mrad4mean = np.average(self.data_dict.raw['mrad4.6'])
        mrad7Mean = np.average(self.data_dict.raw['mrad7'])
        mrad15Mean = np.average(self.data_dict.raw['mrad15'])
        mrad25Mean = np.average(self.data_dict.raw['mrad25'])
        mrad46Mean = np.average(self.data_dict.raw['mrad46'])
        


        mrad4SEM = stats.sem(self.data_dict.raw['mrad4.6']) # stats.sem again
        mrad7SEM = stats.sem(self.data_dict.raw['mrad7'])
        mrad15SEM = stats.sem(self.data_dict.raw['mrad15'])
        mrad25SEM = stats.sem(self.data_dict.raw['mrad25'])
        mrad46SEM = stats.sem(self.data_dict.raw['mrad46'])


        df = len(self.data_dict.raw['mrad25']) - 1
        alpha = 0.025
        cv = stats.t.ppf(1.0 - alpha, df)
        uncertainty25 = mrad25SEM * cv
        uncertainty7 = mrad7SEM * cv
        uncertainty4 = mrad4SEM * cv
        uncertainty15 = mrad25SEM * cv
        uncertainty46 = mrad46SEM * cv

        self.data_dict.summary_stats= {'mrad25mean': mrad25Mean, 'mrad25stderr': mrad25SEM,'uncertainty25': uncertainty25, 
                                       'mrad7mean': mrad7Mean, 'mrad7stderr': mrad7SEM,'uncertainty7': uncertainty7,
                                        'mrad15mean': mrad15Mean, 'mrad15stderr': mrad15SEM,'uncertainty15': uncertainty15,
                                        'mrad46mean': mrad46Mean, 'mrad46stderr': mrad46SEM,'uncertainty46': uncertainty46,
                                        'mrad4.6mean': mrad4mean, 'mrad4.6stderr': mrad4SEM,'uncertainty4.6': uncertainty4}

        #____________________________________ removes empty data columns
        self.data_dict.dns_data= [self.data_dict.summary_stats['mrad4.6mean'], self.data_dict.summary_stats['mrad7mean'],
        self.data_dict.summary_stats['mrad15mean'], self.data_dict.summary_stats['mrad25mean'], 
        self.data_dict.summary_stats['mrad46mean']]
        
        copy_of_dns= copy.deepcopy(self.data_dict.dns_data) # this is here so iteration makes sense below
        #check that this works
        for value, mrad, ydat in zip([4.6/2, 7/2, 15/2, 25/2, 46/2], [mrad4mean, mrad7Mean, mrad15Mean, mrad25Mean, mrad46Mean], copy_of_dns):
            if mrad == 0:
                self.data_dict.non_zero_ap.remove(value)
                self.data_dict.dns_data.remove(ydat)
        # cleaned_vals=[(mrad, value) for mrad, value in zip( [4.6/2, 7/2, 15/2, 25/2, 46/2], self.data_dict.dns_data) if mrad!=0]
        #       
        self.fit_specularity()
        self.fit_specularity2()
        self.fit_specularity3()
        #print(self.data_dict.sigma2, self.data_dict.fit_sig, 'New method with covariace')
        print(self.data_dict.sigma, 'tuckers 1 parameter fit for specularity')
        print(np.average(self.data_dict.sigma_arr), '2 parameter fit for specularity')
        self.data_dict.summary_stats['sig_uncertainty']=stats.t.ppf(1.0 - alpha, len(self.data_dict.sigma_arr) - 1)*stats.sem(self.data_dict.sigma_arr)

        #_____________________________________________
   
    def gaussOutSingle(self, sigma, rhoIn, aperture):
        # Ensure element-wise operations
        rhoGauss = max(rhoIn) * (1 - np.exp(-(aperture / (math.sqrt(2) * sigma))**2))
        rsd = np.linalg.norm(rhoGauss - rhoIn)
        return rsd
    
    def single_gauss_no_sq(self,aperture, sigma):
    # Vectorized implementation using numpy operations
        Gauss = np.max(self.data_dict.dns_data) * (1 - np.exp(-(aperture / (np.sqrt(2) * sigma))**2))
        return Gauss
    
    def single_gauss_2_par(self,aperture, sigma, max_rho):
    # Vectorized implementation using numpy operations
        Gauss = max_rho * (1 - np.exp(-(aperture / (np.sqrt(2) * sigma))**2))
        return Gauss
    def fit_specularity(self):
        # Ensure the correct use of minimize_scalar
        self.data_dict.sigma = minimize_scalar(
            lambda sigma: self.gaussOutSingle(sigma, self.data_dict.dns_data, self.data_dict.non_zero_ap),
            bounds=(0, 10 * max(self.data_dict.non_zero_ap)),
            method='bounded'
        ).x
    def fit_specularity2(self):
        # Ensure non_zero_ap and dns_data are numpy arrays
        aperture = np.array(self.data_dict.non_zero_ap)
        dns_data = np.array(self.data_dict.dns_data)
        
        popt, pcov = curve_fit(
            self.single_gauss_no_sq,
            aperture,  # Independent variable (aperture array)
            dns_data   # Dependent variable (dns_data array)
            )
        
        self.data_dict.sigma2= popt[0]
        self.data_dict.fit_sig= np.sqrt(np.diag(pcov))
    def fit_specularity3(self):
        aperture = np.array(self.data_dict.non_zero_ap)
        dns_data = self.data_dict.spots

        for spot in dns_data:
            popt, pcov = curve_fit(
                self.single_gauss_2_par,
                aperture,  # Independent variable (aperture array)
                spot,   # Dependent variable (dns_data array)
                p0=[self.data_dict.sigma,np.max(self.data_dict.dns_data)], bounds=[[0,0],[np.inf,np.inf]], method='trf'
                )
            self.data_dict.sigma_arr.append(popt[0])
            self.data_dict.rho_arr.append(popt[1])
class measurement_pFlex:
    def __init__(self, soc_txt_file):
        self.populate = 0

class ReportData:
    def __init__(self, data_directory): # arguememt to this class is the directory which contains the 3 types of data, 
        # Set a flag if the the sub directory does not exist
        self.soc_flag = self.dns_flag = self.lambda_flag = self.photo_flag = 1
        self.data_directory = data_directory
        self.soc_directory = data_directory/'soc'
        if not os.path.isdir(self.soc_directory) or not os.listdir(self.soc_directory):
            self.soc_flag = 0
        else:
            self.fileConverter() # calls file converter 
        self.dns_directory = data_directory/'dns'
        if not os.path.isdir(self.dns_directory) or not os.listdir(self.dns_directory):
            self.dns_flag = 0
        self.lambda_directory = data_directory/'lambda1050'
        if not os.path.isdir(self.lambda_directory) or not os.listdir(self.lambda_directory):
            self.lambda_flag = 0
        self.photo_directory = data_directory/'photos'
        if not os.path.isdir(self.photo_directory) or not os.listdir(self.photo_directory):
            self.photo_flag = 0

        self.sample_dict = {} # creates sample dict
        #self.fileConverter() # calls file converter 
        
    def fileConverter(self):
        """
        Converts all .ems files into .txt files in directory
        """
        if len(os.listdir(self.soc_directory))==0:
                print('Empty SOC directory')
        else:
            pass
            """
            if not os.path.exists(self.soc_directory/'txtFiles'):
                    os.mkdir(self.soc_directory/'txtFiles')
            else:
                print('Directory already exists, check contents for appropriate filetypes')
            """
        for item in os.listdir(self.soc_directory):
            #if len(os.listdir(self.soc_directory))==0:
            #    print('No files present - have you taken measurements?')
            pre, ext = os.path.splitext(item)
            if ext == '.ems':
                #destination = self.soc_directory/'txtFiles'/(pre + '.txt')
                destination = self.soc_directory/(pre + '.txt')
                os.replace(self.soc_directory/item, destination)
            else:
                pass
        #self.soc_directory = self.soc_directory/'txtFiles'

    def extract_available_data(self, lambda_standard_file, lambda_spectrum): # arguements are excel file of standards, data about which standard from dropdown
        prev_names_soc=[]
        prev_names_dns=[]
        def find_closest_match(sample_id, available_ids, threshold=95):
            # Perform fuzzy matching
            matches = process.extract(sample_id, available_ids)
    
            # Get the highest score
            highest_score = matches[0][1]
    
            # Filter out all matches that have the highest score
            best_matches = [match for match in matches if match[1] == highest_score]
            '''
            # If more than one match has the highest score, return the original sample_id
            if len(best_matches) > 1:
                print('A sample name does not match the other names in other measurement folders.\n There are multiple similar files to match to in the other folder. Make sure your graphs appear as you want.')
                return sample_id
            '''
            # Otherwise, return the closest match
            if highest_score > threshold:
                print(sample_id+ ' closest match is '+ best_matches[0][0])
                return sample_id
                
            else:
                #print('No matches found in previous folder.\n You may see this message if you have different numbers of SOC, dns, and L1050 samples. Make sure your graphs appear as you want.')
                print('No closest match found')
                return sample_id
        

        if self.soc_flag: # if the appropriate directory exists
            for sample_dir in natsorted(os.listdir(self.soc_directory)): # sorts alphabetically and numerically # sample_dir
                sample_file= os.listdir(os.path.join(self.soc_directory, sample_dir))[0]
                sample_id = sample_file.split('.')[0] # takes file name before file type suffix
                prev_names_soc.append(sample_dir) # adds names to a bank
                soc_sample_data = measurement_SOC(os.path.join(os.path.join(self.soc_directory, sample_dir),sample_file)) # creates class object with appropriate arguement
                soc_sample_data.summary_stats()

                if sample_dir not in self.sample_dict.keys():
                    self.sample_dict[sample_dir] = {}
                self.sample_dict[sample_dir]['soc_data'] = soc_sample_data 
        
        if self.dns_flag: # if the appropriate directory exists
            for sample_dir in natsorted(os.listdir(self.dns_directory)): # changed sample_file to sample_dir
                
                sample_file= os.listdir(os.path.join(self.dns_directory, sample_dir))[0] # added this line, only takes the first element
                sample_id = sample_file.split('.')[0]
                prev_names_dns.append(sample_dir) #sample_id--> sample file # all of the names have 
                dns_sample_data = measurement_DNS(os.path.join(os.path.join(self.dns_directory, sample_dir),sample_file))
                print('START messages from dns folder of '+sample_dir+'\n')
                dns_sample_data.summary_stats()
                
                if sample_dir not in prev_names_soc and self.soc_flag: # if the name is not in the bank, find the closet match, rename id to closest match if the match score is high. If low score, dont change sample id, if matching high scores, do not change.
                    print(sample_dir+ ' is not in the soc folder')
                    sample_dir=find_closest_match(sample_dir,prev_names_soc,threshold=95)
                    
                
                if sample_dir not in self.sample_dict.keys():
                    self.sample_dict[sample_dir] = {}
                self.sample_dict[sample_dir]['dns_data'] = dns_sample_data
                print('---------------------------------------------------------\n')
        if self.lambda_flag: # if the appropriate directory exists
            #lambda_data = {}
            for sample_dir in natsorted(os.listdir(self.lambda_directory)): # loops over the sample sub folders in the Lambda directory
                sample_id = sample_dir # this ID is different from the other two IDS becuase below the file 'L1050' is another folder representing each sample
                lambda_sample_data = measurement_Lambda1050(self.lambda_directory/sample_dir, lambda_standard_file, lambda_spectrum) # see line 74 run MRT, Lambda_directory is the data_directory/L1050, this is called on each sub folder which contains the deg files 
                print('START messages from lambda1050 folder of '+sample_id+'\n')
                lambda_sample_data.summary_stats()

                if sample_id not in prev_names_soc and self.soc_flag: # change this
                    print(sample_id+' is not in the soc folder')
                    sample_id=find_closest_match(sample_id,prev_names_soc,threshold=95)

                if sample_id not in prev_names_dns and self.dns_flag:
                    print(sample_id+' is not in the dns folder')
                    sample_id=find_closest_match(sample_id,prev_names_dns,threshold=95)

                if sample_id not in self.sample_dict.keys():
                    self.sample_dict[sample_id] = {}
                self.sample_dict[sample_id]['lambda_data'] = lambda_sample_data 
                print('----------------------------------------------------------\n')
        # for the plotting structure to make sense, L1050 data should be stored in a folder with the same name as the file names of the 
        # SOC and DNS data

    def report_plots4(self, output_dir):
        dns_all=[]
        soc_all=[]
        lambda_all=[]
        for sample in self.sample_dict: # use this loop to construct average overall averaged figure
            sample_data = self.sample_dict[sample]
            title_str = sample

            #if self.soc_flag and self.dns_flag and self.lambda_flag:
            plot_folder = os.path.join(output_dir, "Plot Folder")
            os.makedirs(plot_folder, exist_ok=True)
            deg_file_folder= os.path.join(output_dir, "Deg Files from L1050 Folder")
            os.makedirs(deg_file_folder, exist_ok=True)

            bands = [(335+380)/2, (400+540)/2, (480+600)/2, (590+720)/2, (700+1100)/2, (1000+1700)/2, (1700+2500)/2]
                
            plt.figure()
            plt.xlabel('Wavelength band [nm]')
            plt.ylabel('Mean % Reflectance')
            plt.xlim(250,2500)
            plt.ylim(0,100)
            plt.grid()
            plt.title(title_str + ' Reflectance')
            leg=[]
            if self.sample_dict.get(sample, {}).get('dns_data') is not None and self.dns_flag:

                dnsY=sample_data['dns_data'].data_dict.dns_data
                dns_all.append(dnsY)
                dnsX = []
                for item in dnsY:
                    dnsX.append(660)
                plt.scatter(dnsX,dnsY, marker='+', color='r', zorder=3)
                leg.append('DNS Data')
            if self.sample_dict.get(sample, {}).get('soc_data') is not None and self.soc_flag:

                soc_dat=[sample_data['soc_data'].data_dict.bandaverage[band]['totav'] for band in sample_data['soc_data'].data_dict.specbands]
                #soc_dat_corr=[sample_data['soc_data'].data_dict.correction[band]['tot_cor'] for band in sample_data['soc_data'].data_dict.specbands]
                plt.scatter(bands, soc_dat, color='black')
                soc_all.append(soc_dat)
                leg.append('SOC Data')

            if self.sample_dict.get(sample, {}).get('lambda_data') is not None and self.lambda_flag:
                lambda_all.append(sample_data['lambda_data'].data_dict.averaged_deg)
                plt.plot(sample_data['lambda_data'].spectrum, sample_data['lambda_data'].data_dict.averaged_deg)
                leg.append('Lambda Data')
                
                data = sample_data['lambda_data'].data_dict.all_degs  

                # Create column names dynamically
                columns = [f"Column{i+1}" for i in range(len(data))]

                # Transpose and create DataFrame
                deg_frame = pd.DataFrame(list(zip(*data)), columns=columns)
                # add columns 
                if self.sample_dict.get(sample, {}).get('soc_data') is not None and self.soc_flag:
                    # Fixed column index for column G (0-based index)
                    col_index = 6  # Column G

                    # Ensure at least 3 rows
                    while deg_frame.shape[0] < 3:
                        deg_frame.loc[len(deg_frame)] = [np.nan] * deg_frame.shape[1]

                    # Ensure enough columns
                    needed_cols = col_index + max(len(bands), len(soc_dat)) + 1
                    while deg_frame.shape[1] < needed_cols:
                        deg_frame[deg_frame.shape[1]] = np.nan

                    # Allow mixed types in target column
                    #deg_frame.iloc[:, col_index] = deg_frame.iloc[:, col_index].astype(str)

                    # Insert data
                    #deg_frame.iloc[0, col_index] = ""  # blank cell
                    deg_frame.iloc[1, col_index+1:col_index+1+len(bands)] = bands
                    deg_frame.iloc[2, col_index+1:col_index+1+len(soc_dat)] = soc_dat
                """
                if self.sample_dict.get(sample, {}).get('dns_data') is not None:
                    # Fixed column index for column G (0-based index)
                    col_index = 15  # Column G

                    # Ensure at least 3 rows
                    while deg_frame.shape[0] < 3:
                        deg_frame.loc[len(deg_frame)] = [np.nan] * deg_frame.shape[1]

                    # Ensure enough columns
                    needed_cols = col_index + max(len(sample_data['dns_data'].data_dict.non_zero_ap), len(dnsY)) + 1
                    while deg_frame.shape[1] < needed_cols:
                        deg_frame[deg_frame.shape[1]] = np.nan

                    # Allow mixed types in target column
                    #deg_frame.iloc[:, col_index] = deg_frame.iloc[:, col_index].astype(str)

                    # Insert data
                    #deg_frame.iloc[0, col_index] = ""  # blank cell
                    deg_frame.iloc[1, col_index+1:col_index+1+len(bands)] = sample_data['dns_data'].data_dict.non_zero_ap
                    deg_frame.iloc[2, col_index+1:col_index+1+len(soc_dat)] = dnsY
                    """
                output_directory = deg_file_folder  # Directory where you want to save the file
                file_name = title_str+" deg file.xlsx"         # Desired title and file name
                file_path = os.path.join(output_directory, file_name)
                # Save to Excel
                deg_frame.to_excel(file_path, index=False, engine="xlsxwriter")

            if leg:
                plt.legend(leg)
            
            output_directory = plot_folder  # Directory where you want to save the file
            file_name = title_str+" Reflectance.png"         # Desired title and file name
            file_path = os.path.join(output_directory, file_name)
            plt.savefig(file_path)
            self.sample_dict[sample]['reflectance_plot_path']= file_path
            #------------------------------------------------------------- Plot the fitted specularity function
            if self.sample_dict.get(sample, {}).get('dns_data') is not None:
                
                x_data = np.linspace(0, 50, 100)
                # Assuming rhoIn and self.sigma are already defined
                #rhoIn_max = max(sample_data['dns_data'].data_dict.dns_data)
                # Define the function for rhoGauss
                rhoGauss = lambda aperture: np.mean(sample_data['dns_data'].data_dict.rho_arr) * (1 - np.exp(-(aperture / (math.sqrt(2) * np.mean(sample_data['dns_data'].data_dict.sigma_arr)))**2)) 
                # Apply the function to the x_data array
                y_data = np.array([rhoGauss(aperture) for aperture in x_data])
                #--------------------------------------------------------------
                plt.figure()
                plt.plot(x_data, y_data)
                plt.scatter(sample_data['dns_data'].data_dict.non_zero_ap, sample_data['dns_data'].data_dict.dns_data, marker='+', color='red')
                plt.xlim(0,25)
                plt.ylim(0,100)
                plt.xlabel('Aperture angle')
                plt.ylabel('Mean % Reflectance')
                plt.xticks([0,5,10,15,20,25,30,35,40,45,50])
                plt.legend(['Fitted line [1-Gaussian(σ)]','DNS Data'])
                plt.title(title_str+' Specularity')
                plt.grid()

                #--------------------------- trying to put the plot into a reasonable place in the dictionary
                output_directory = plot_folder  # Directory where you want to save the file
                file_name = title_str+"Specularity.png"         # Desired title and file name
                file_path = os.path.join(output_directory, file_name)
                plt.savefig(file_path)
                self.sample_dict[sample]['specularity_plot_path']= file_path


        # Create overall averaged plot across all samples. This does not need to be within the for loop but I am doing it to store this 
        # with the other plots for each sample
        #averaged_dns = [sum(elements) / len(elements) for elements in zip(*dns_all)]
        averaged_soc = [sum(elements) / len(elements) for elements in zip(*soc_all)]
        averaged_lambda= [sum(elements) / len(elements) for elements in zip(*lambda_all)]

        #------------------------------------------------------ saving the average file
        for sample in self.sample_dict:
            output_directory = plot_folder  # Directory where you want to save the file
            file_name = "Averaged Plot.png"         # Desired title and file name
            file_path = os.path.join(output_directory, file_name)
            plt.figure()
            #plt.scatter(dnsX,averaged_dns, marker='+', color='r', zorder=3)
            if self.soc_flag and self.sample_dict.get(sample, {}).get('soc_data') is not None:
                plt.scatter(bands,averaged_soc, color='black')
            if self.lambda_flag and self.sample_dict.get(sample, {}).get('lambda_data') is not None:
                plt.plot(self.sample_dict[sample]['lambda_data'].spectrum, averaged_lambda)
            plt.xlabel('Wavelength band [nm]')
            plt.ylabel('Mean % Reflectance')
            plt.xlim(250,2500)
            plt.ylim(0,100)
            plt.legend(['SOC Data','L1050 Data']) # L1050 is last, DNS data is first, SOC middle
            plt.title('Averaged Plot Across Samples')
            plt.grid()
            plt.savefig(file_path)
            self.sample_dict[sample]['averaged_plot_path']= file_path
