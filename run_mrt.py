import numpy as np
import math
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import pandas as pd

import report_classes
import meas_classes
import analysis_classes

import datetime

global sheet_names
sheet_names = []

def open_directory():
    global data_directory
    data_directory = Path( filedialog.askdirectory() )

def open_output_dir():
    global output_dir
    output_dir = Path ( filedialog.askdirectory() )

def open_lambda_standard_file():
    global lambda_standard_file
    lambda_standard_file = filedialog.askopenfile(mode='r', filetypes=[("Excel Files", "*.xlsx")])
    lambda_file = pd.ExcelFile(lambda_standard_file.name)
    
    sheet_names = lambda_file.sheet_names

    global drop_selected
    drop_selected = tk.StringVar()
    drop_selected.set(sheet_names[0])

    lambda_label = tk.Label(text = "Select lambda standard spectrum: ", font=("Roboto", 12))
    lambda_dropdown = tk.OptionMenu(window, drop_selected, *sheet_names)

    lambda_label.grid(row=3, column=0, pady=10)
    lambda_dropdown.grid(row=3, column=1, pady=10)
    


def generate_report(manufacturer_entry, sample_entry, subsample_entry, discussion_text, name_entry, email_entry):
    manufacturer = manufacturer_entry.get()
    sample_type = sample_entry.get()
    sample_subtype = subsample_entry.get()

    name = name_entry.get()
    email = email_entry.get()
    
    discussion = discussion_text.get("1.0", "end-1c")
    date = datetime.date.today()

    new_report = report_classes.Report(manufacturer, sample_type, sample_subtype, name, email, date, discussion, data_directory, output_dir)

    meas_data = meas_classes.ReportData(data_directory)
    meas_data.extract_available_data(lambda_standard_file.name, drop_selected)
    meas_data.report_plots()

    new_report.generate_pdf(meas_data)

window = tk.Tk()

#labels
greeting = tk.Label(text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
data_label = tk.Label(text = "Select data directory: ", font=("Roboto", 12))
lambdas_label = tk.Label(text = "Select lambda standard file: ", font=("Roboto", 12), justify="left", anchor="w")
report_identifier_label = tk.Label(text = "Report Identifier Inputs", font=("Roboto", 12), justify="left", anchor="w")
manu_label = tk.Label(text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
sample_label = tk.Label(text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
subsample_label = tk.Label(text = "Enter Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")
header_label = tk.Label(text = "Header Inputs", font=("Roboto", 12), justify="left", anchor="w")
name_label = tk.Label(text = "Name: ", font=("Roboto", 12), justify="left", anchor="w")
email_label = tk.Label(text = "Email: ", font=("Roboto", 12), justify="left", anchor="w")
discussion_label = tk.Label(text = "Write Discussion: ", font=("Roboto", 12), justify="left", anchor="w")
output_label = tk.Label(text = "Specify output directory: ", font=("Roboto", 12), justify="left", anchor="w")

spacer1 = tk.Label(window, text="")
spacer2 = tk.Label(window, text="")
spacer3 = tk.Label(window, text="")
spacer4 = tk.Label(window, text="")
spacer5 = tk.Label(window, text="")



#buttons
data_button = tk.Button(window, command=open_directory, text = "Browse", font=("Roboto", 12))
lambdas_button = tk.Button(window, command=open_lambda_standard_file, text = "Browse", font=("Roboto", 12))
output_button = tk.Button(window, command=open_output_dir, text = "Browse", font=("Roboto", 12))
generate_report_button = tk.Button(window, command= lambda: generate_report(manufacturer_entry, sample_entry, subsample_entry, discussion_text, name_entry, email_entry), text = "GENERATE REPORT", font=("Roboto", 12), foreground="white", background='#50C878')


#entry
manufacturer_entry = tk.Entry(window)
sample_entry = tk.Entry(window)
subsample_entry = tk.Entry(window)
name_entry = tk.Entry(window)
email_entry = tk.Entry(window)

#text
discussion_text = tk.Text(window, wrap=tk.WORD, height=20, width=60)

# #dropdown menu
drop_selected = tk.StringVar()
lambda_dropdown = tk.OptionMenu(window, drop_selected, sheet_names)

#if lambdas_button is pressed: 


#grid layout
greeting.grid(row=0, column=0, sticky='n', columnspan=2)
data_label.grid(row=1, column=0, pady=10, padx=50, sticky=tk.W)
data_button.grid(row=1, column=1, pady=10)
lambdas_label.grid(row=2, column=0, pady=10, padx=50, sticky=tk.W)
lambdas_button.grid(row=2, column=1, pady=10)

report_identifier_label.grid(row=4, column=0, columnspan=2, padx=50, pady=10)
manu_label.grid(row=5, column=0, padx=50, sticky=tk.W)
manufacturer_entry.grid(row=5, column=1, padx=10)
sample_label.grid(row=6, column=0, padx=50, sticky=tk.W)
sample_entry.grid(row=6, column=1, padx=10)
subsample_label.grid(row=7, column=0, padx=50, sticky=tk.W)
subsample_entry.grid(row=7, column=1, padx=10)
spacer1.grid(row=8, column=0)
header_label.grid(row=9, column=0, columnspan=2, pady=10)
name_label.grid(row=10, column=0, padx=50, sticky=tk.W)
name_entry.grid(row=10, column=1, padx=10)
email_label.grid(row=11, column=0, padx=50, sticky=tk.W)
email_entry.grid(row=11, column=1, padx=10)
spacer2.grid(row=12, column=0)
# discussion_label.grid(row=13, column=0, columnspan=2)
# discussion_text.grid(row=14, column=0, columnspan=2, padx=10)
spacer3.grid(row=15, column=0)
output_label.grid(row=16, column=0)
output_button.grid(row=16, column=1)
spacer4.grid(row=17, column=0)
generate_report_button.grid(row=18, column=0, columnspan=2)
spacer5.grid(row=19, column=0)



window.mainloop()