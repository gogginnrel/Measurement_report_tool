import numpy as np
import math
import os
from pathlib import Path
from tkinter import Tk
from tkinter.filedialog import askdirectory, askopenfilename, askopenfile

import report_classes
import measurement_classes
import analysis_classes

import datetime

# input report identifiers

manufacturer = 'alanod'
sample_type = 'reflector'
sample_subtype = 'front-surface aluminum'
date = datetime.date.today()

sample_dict = {}
sample_dict.update({'Manufacturer': manufacturer})
sample_dict.update({'Sample Type': sample_type})
sample_dict.update({'Sample Subtype': sample_subtype})
sample_dict.update({'Lambda Spectrum': 'Diffuse100'})
sample_dict.update({'Sample Subtype Material': 'Somewhat'})
sample_dict.update({'Sample Subtype Surface': 'Somewhat'})
sample_dict.update({'Sample Subtype Thickness': 'Somewhat'})

authreq_dict = {}
authreq_dict.update({'Author Name': 'Milo Davis'})
authreq_dict.update({'Author Email': 'Milo.Davis@nrel.gov'})
authreq_dict.update({'Author Phone': '209-627-6282'})

authreq_dict.update({'Requestor Name': 'Stephanie Meyen'})
authreq_dict.update({'Requestor Email': 'Stephanie.Meyen@nrel.gov'})
authreq_dict.update({'Requestor Phone': '123-123-1234'})
authreq_dict.update({'Requestor Address Street': 'Text intentionally left blank'})
authreq_dict.update({'Requestor Address CSZ': 'Text intentionally left blank'})

#data_directory = Path('C:/Users/tfarrell/OneDrive - NREL/Optical Support/Advanced Optical Materials Lab/Reflectance measurements/Reflectance reports/_template')

data_directory = Path(askdirectory(title="Select folder where measurements are kept"))
lambda_file =  askopenfile(mode='r', filetypes=[("Excel Files", "*.xlsx")])

output_directory = Path('C:\\Users\\mdavis2\\Documents')

new_report = report_classes.Report(sample_dict, authreq_dict, date, data_directory, output_directory)

meas_data = measurement_classes.ReportData(data_directory)
meas_data.extract_available_data(lambda_file, sample_dict['Lambda Spectrum'])
meas_data.report_plots()

new_report.generate_pdf(meas_data)







