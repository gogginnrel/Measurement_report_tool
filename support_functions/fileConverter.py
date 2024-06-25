from tkinter import Tk
from tkinter.filedialog import askdirectory, askopenfilename
import pathlib
import configuration as cf
import os

rootPath = pathlib.Path("C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data/")
data_dirs = ["Test_1_Isothermal", "Test_2_TempCycling", "Test_3_ComboModes1", "Test_4_ComboModes2"]
gen_dirs = ["Ashalim", "Ivanpah", "Dubai", "Dubai - 800 C", "Dubai - 900 C"]
meas_dirs = ["SOC", "ET100"]

for folder in os.listdir(rootPath):
    if folder in data_dirs:
        check_dir = rootPath/folder
        # Check Gen 1 and Gen 2 folders
        for folder in os.listdir(check_dir):
            check_gen_dir = check_dir/folder
            for folder in os.listdir(check_gen_dir):
                if folder in gen_dirs:
                    site_dir = check_gen_dir/folder
                    for folder in os.listdir(site_dir):
                        interval_dir = site_dir/folder
                        for folder in os.listdir(interval_dir):
                            if folder in meas_dirs:
                                rootDir = interval_dir/folder
                                cf.fileConverter(rootDir)
# rootDir = pathlib.Path(askdirectory(initialdir=rootPath, title='Select SOC or ET100 folder to convert to txt'))

# cf.fileConverter(rootDir)