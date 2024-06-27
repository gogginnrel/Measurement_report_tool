import numpy as np
import math
import os
from pathlib import Path
from tkinter import Tk
from tkinter.filedialog import askdirectory, askopenfilename

import report_classes
import meas_classes
import analysis_classes

import datetime

# input report identifiers

manufacturer = 'alanod'
sample_type = 'reflector'
sample_subtype = 'front-surface aluminum'
date = datetime.date.today()

#data_directory = Path('C:/Users/tfarrell/OneDrive - NREL/Optical Support/Advanced Optical Materials Lab/Reflectance measurements/Reflectance reports/_template')

data_directory = Path(askdirectory(title="Select folder where measurements are kept"))

new_report = report_classes.Report(manufacturer, sample_type, sample_subtype, date, data_directory)

meas_data = meas_classes.ReportData(data_directory)
meas_data.extract_available_data()
meas_data.report_plots()

new_report.generate_pdf(meas_data)







