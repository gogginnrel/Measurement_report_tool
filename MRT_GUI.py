import numpy as np
import math
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import report_classes
import meas_classes
import analysis_classes

import datetime

def open_directory():
    global data_directory
    data_directory = Path( filedialog.askdirectory() )

def open_file():
    global srs_file
    srs_file = filedialog.askopenfile()


def generate_report(manufacturer_text, sample_text, subsample_text, discussion_text):
    manufacturer = manufacturer_text.get("1.0", "end-1c")
    sample_type = sample_text.get("1.0", "end-1c")
    sample_subtype = subsample_text.get("1.0", "end-1c")
    
    discussion = discussion_text.get("1.0", "end-1c")
    date = datetime.date.today()

    new_report = report_classes.Report(manufacturer, sample_type, sample_subtype, date, discussion, data_directory)

    meas_data = meas_classes.ReportData(data_directory)
    meas_data.extract_available_data()
    meas_data.report_plots()

    new_report.generate_pdf(meas_data)