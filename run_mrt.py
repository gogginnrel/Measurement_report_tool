import numpy as np
import math
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd

import report_classes
import meas_classes
import analysis_classes

import datetime

global sheet_names
sheet_names = []


class windows(tk.Tk):
    def __init__(self, *args, **kwargs):
        tk.Tk.__init__(self, *args, **kwargs)
        self.wm_title("Measurement Report Tool")

        container = tk.Frame(self, height=400, width=700)
        #container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=2)

        container.grid(row=0, column=0, columnspan=2, sticky="nsew")

        self.frames = {}

        # for F in (MainPage, AuthorPage):
        #     frame = F(parent=container, controller=self)

        #     self.frames[F] = frame
        #     frame.grid(row=0, column=0, sticky="nsew")

        self.frames["MainPage"] = MainPage(parent=container, controller=self)
        self.frames["SamplePage"] = SamplePage(parent=container, controller=self)
        self.frames["AuthorRequestorPage"] = AuthorRequestorPage(parent=container, controller=self)

        self.frames["MainPage"].grid(row=0, column=0, sticky="nsew")
        self.frames["SamplePage"].grid(row=0, column=0, sticky="nsew")
        self.frames["AuthorRequestorPage"].grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainPage")
        
    def show_frame(self, page_num):
        frame = self.frames[page_num]
        frame.tkraise()

    def open_directory(self):
        self.data_directory = Path( filedialog.askdirectory() )

    def open_output_dir(self):
        self.output_dir = Path ( filedialog.askdirectory() )

    def generate_report(self):   
        #discussion = discussion_text.get("1.0", "end-1c")
        main = self.frames["MainPage"]
        sample = self.frames["SamplePage"]
        authreq = self.frames["AuthorRequestorPage"]

        manufacturer = sample.manufacturer_entry.get()
        sample_type = sample.sample_entry.get()
        sample_subtype = sample.subsample_entry.get()
        lambda_spectrum = main.drop_selected.get()

        name = authreq.name_entry.get()
        email = authreq.email_entry.get()

        date = datetime.date.today()

        new_report = report_classes.Report(manufacturer, sample_type, sample_subtype, name, email, date, self.data_directory, self.output_dir)

        meas_data = meas_classes.ReportData(data_directory)
        meas_data.extract_available_data(lambda_standard_file.name, self.drop_selected)
        meas_data.report_plots()

        new_report.generate_pdf(meas_data)


class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)

        #labels
        greeting = tk.Label(self, text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
        data_label = tk.Label(self, text = "Select data directory: ", font=("Roboto", 12))
        lambdas_label = tk.Label(self, text = "Select lambda standard file: ", font=("Roboto", 12), justify="left", anchor="w")
        sample_inputs_label = tk.Label(self, text = "Enter Sample Information: ", font=("Roboto", 12), justify="left", anchor="w")
        authreq_inputs_label = tk.Label(self, text = "Enter Author/Requestor Information: ", font=("Roboto", 12), justify="left", anchor="w")
       
    
        discussion_label = tk.Label(self, text = "Write Discussion: ", font=("Roboto", 12), justify="left", anchor="w")
        output_label = tk.Label(self, text = "Specify output directory: ", font=("Roboto", 12), justify="left", anchor="w")

        spacer1 = tk.Label(self, text="")
        spacer2 = tk.Label(self, text="")
        spacer3 = tk.Label(self, text="")
        spacer4 = tk.Label(self, text="")
        spacer5 = tk.Label(self, text="")



        #buttons
        data_button = tk.Button(self, command= controller.open_directory, text = "Browse", font=("Roboto", 12))
        lambdas_button = tk.Button(self, command= self.open_lambda_standard_file, text = "Browse", font=("Roboto", 12))
        sample_info_button = tk.Button(self, command= lambda: controller.show_frame("SamplePage"), text="Sample Info", font=("Roboto", 12))
        authreq_info_button = tk.Button(self, command= lambda: controller.show_frame("AuthorRequestorPage"), text="People Info", font=("Roboto", 12))
        output_button = tk.Button(self, command= controller.open_output_dir, text = "Browse", font=("Roboto", 12))
        generate_report_button = tk.Button(self, command= lambda: controller.generate_report(), text = "GENERATE REPORT", font=("Roboto", 12), foreground="white", background='#50C878')


        #dropdown menu
        self.drop_selected = tk.StringVar()
        self.lambda_dropdown = tk.OptionMenu(self, self.drop_selected, sheet_names)



        #grid layout
        greeting.grid(row=0, column=0, columnspan=2)
        data_label.grid(row=1, column=0, pady=10, padx=50, sticky=tk.W)
        data_button.grid(row=1, column=1, pady=10, padx=50)
        lambdas_label.grid(row=2, column=0, pady=10, padx=50, sticky=tk.W)
        lambdas_button.grid(row=2, column=1, pady=10)

        spacer1.grid(row=4, column=0)
        sample_inputs_label.grid(row=5, column=0, columnspan=2)
        sample_info_button.grid(row=6, column=0, columnspan=2)

        spacer2.grid(row=7, column=0)
        authreq_inputs_label.grid(row=8, column=0, columnspan=2)
        authreq_info_button.grid(row=9, column=0, columnspan=2)
        
        spacer3.grid(row=30, column=0)

        output_label.grid(row=31, column=0, pady=10, padx=50)
        output_button.grid(row=31, column=1, sticky=tk.W)
        spacer4.grid(row=33, column=0)
        generate_report_button.grid(row=34, column=0, columnspan=2)
        spacer5.grid(row=35, column=0)

    def open_lambda_standard_file(self):
        self.lambda_standard_file = filedialog.askopenfile(mode='r', filetypes=[("Excel Files", "*.xlsx")])
        lambda_file = pd.ExcelFile(self.lambda_standard_file.name)
        
        sheet_names = lambda_file.sheet_names

        self.drop_selected = tk.StringVar()
        self.drop_selected.set(sheet_names[0])

        lambda_label = tk.Label(self, text = "Select lambda standard spectrum: ", font=("Roboto", 12))
        self.lambda_dropdown = tk.OptionMenu(self, self.drop_selected, *sheet_names)

        lambda_label.grid(row=3, column=0, pady=10)
        self.lambda_dropdown.grid(row=3, column=1, pady=10)




class SamplePage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Enter Sample Information", foreground = "white", background='#0079C2', height=1, width = 40, font=("Roboto", 13))
        label.grid(row=0, column=0, columnspan=2)

        #labels
        manu_label = tk.Label(self, text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
        sample_label = tk.Label(self, text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
        subsample_label = tk.Label(self, text = "Enter Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")
        sample_size_label = tk.Label(self, text = "Enter Sample Size (nxm): ", font=("Roboto", 12), justify="left", anchor="w")

        #entries 
        self.manufacturer_entry = tk.Entry(self)
        self.sample_entry = tk.Entry(self)
        self.subsample_entry = tk.Entry(self)
        self.sample_size_entry = tk.Entry(self)

        #label grid placement
        manu_label.grid(row=1, column=0, padx=50, sticky=tk.W)
        sample_label.grid(row=2, column=0, padx=50, sticky=tk.W)
        subsample_label.grid(row=3, column=0, padx=50, sticky=tk.W)
        sample_size_label.grid(row=4, column=0, padx = 50, sticky=tk.W)

        #entry grid placement
        self.manufacturer_entry.grid(row=1, column=1, padx=10)
        self.sample_entry.grid(row=2, column=1, padx=10)
        self.subsample_entry.grid(row=3, column=1, padx=10)
        self.sample_size_entry.grid(row=4, column=1, padx=10)


        switch_window_button = tk.Button(
            self,
            text="Go back to the Main Page",
            command=lambda: self.validation(controller)
            #command=lambda: controller.show_frame("MainPage"),
        )
        switch_window_button.grid(row=5, column=0, columnspan=2)

    def validation(self, controller):
        inputs = []
        inputs.append(self.manufacturer_entry.get())
        inputs.append(self.sample_entry.get())
        inputs.append(self.subsample_entry.get())
        inputs.append(self.sample_size_entry.get())

        empty = 0
        for i in inputs:    
            if len(i) == 0:
                empty = empty + 1
            
        if empty != 0:
            msg = "Spaces cannot be empty"
            messagebox.showinfo('Message', msg)
        elif empty == 0:
            controller.show_frame("MainPage") 

class AuthorRequestorPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Enter Author/Requestor Information", foreground = "white", background='#0079C2', height=1, width = 40, font=("Roboto", 13))
        label.grid(row=0, column=0, columnspan=2)

        #labels
        # manu_label = tk.Label(self, text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
        # sample_label = tk.Label(self, text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
        # subsample_label = tk.Label(self, text = "Enter Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")
        # sample_size_label = tk.Label(self, text = "Enter Sample Size (nxm): ", font=("Roboto", 12), justify="left", anchor="w")

        header_label = tk.Label(self, text = "Header Inputs", font=("Roboto", 12), justify="left", anchor="w")
        name_label = tk.Label(self, text = "Name: ", font=("Roboto", 12), justify="left", anchor="w")
        email_label = tk.Label(self, text = "Email: ", font=("Roboto", 12), justify="left", anchor="w")

        #entries 
        self.name_entry = tk.Entry(self)
        self.email_entry = tk.Entry(self)

        #label grid placement
        name_label.grid(row=1, column=0, padx=50, sticky=tk.W)
        email_label.grid(row=2, column=0, padx=50, sticky=tk.W)
        
        #entry grid placement
        self.name_entry.grid(row=1, column=1, padx=10)
        self.email_entry.grid(row=2, column=1, padx=10)

        switch_window_button = tk.Button(
            self,
            text="Go back to the Main Page",
            command=lambda: self.validation(controller)
            #command=lambda: controller.show_frame("MainPage"),
        )
        switch_window_button.grid(row=5, column=0, columnspan=2)

    def validation(self, controller):
        inputs = []
        inputs.append(self.name_entry.get())
        inputs.append(self.email_entry.get())

        empty = 0
        for i in inputs:    
            if len(i) == 0:
                empty = empty + 1
            
        if empty != 0:
            msg = "Spaces cannot be empty"
            messagebox.showinfo('Message', msg)
        elif empty == 0:
            controller.show_frame("MainPage") 



if __name__ == "__main__":
    testObj = windows()
    testObj.mainloop()






# window.mainloop()