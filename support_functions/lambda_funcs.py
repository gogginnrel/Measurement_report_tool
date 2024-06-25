import pandas as pd
import numpy as np
import pathlib
from matplotlib import pyplot as plt

class LambdaScan:
    def __init__(self):
        self.root_file = 0
        self.swv = 0
        self.raw_data = {} # holds everything including weights, controls, and blank scans if available
        self.result_spectra = {}
        self.standard = list(pd.read_csv('refs/srs02010.csv')['%R'])
        self.weights = list(pd.read_csv('refs/astmWeights.csv')['Weight'])
        self.wavelengths = list(pd.read_csv('refs/astmWeights.csv')['nm'])

    def load_sample_scan(self, scan_path):
        self.sample = list(pd.read_csv(scan_path)[' %R'])
        
    def load_blank_scan(self, scan_path):
        self.blank = list(pd.read_csv(scan_path)[' %R'])

    def load_control_scan(self, scan_path):
        self.control = list(pd.read_csv(scan_path)[' %R'])

    def process_spectrum(self):
        self.calculated_r = [(self.sample[idx]-self.blank[idx])/(x-self.blank[idx])*self.standard[idx] for idx, x in enumerate(self.control)]

    def calculate_swv(self):
        self.weighted_spectrum = [x*self.calculated_r[idx] for idx, x in enumerate(self.weights)]
        self.swv = (sum(self.weighted_spectrum)-(self.weighted_spectrum[0]/2)-(self.weighted_spectrum[-1])/2)/(sum(self.weights)-(self.weights[0]/2)-(self.weights[-1]/2))
        self.abs = 1-self.swv

    def plot_scan(self, samp_name):
        
        y = self.calculated_r[50:]
        x = self.wavelengths[50:]
        plt.plot(x, y)
        plt.title('Sample Reflectance ' + samp_name)
        plt.xlabel('Measurement interval')
        plt.ylabel('Reflectance [%R]')
        # plt.xticks(range(max(lenx)), labels=xLabels, rotation=45)
        # plt.ylim(95, 96)
        plt.grid(True)
        self.scan_plot = plt

# root_path = pathlib.Path('C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data/Unweathered reference samples/Dubai/')
root_path = pathlib.Path('C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data/Unweathered reference samples/Dubai/')
sample_path = root_path/'d48_sample.csv'
control_path = root_path/'d48_control.csv'
blank_path = root_path/'d48_blank.csv'


test_scan = LambdaScan()
test_scan.load_sample_scan(str(sample_path))
test_scan.load_control_scan(str(control_path))
test_scan.load_blank_scan(str(blank_path))
test_scan.process_spectrum()
test_scan.calculate_swv()

print(test_scan.swv)
print(test_scan.abs)

test_scan.plot_scan('D48 Unweathered')
plt.show()