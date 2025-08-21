import numpy as np
import math
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import phonenumbers
import re
from typing import Pattern, Iterable
from copy import deepcopy
from dataclasses import dataclass, field
import sys

import measurement_classes
import word_report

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
        
        def check_refs():
            success = True

            if getattr(sys, 'frozen', False):
                base_path = os.path.dirname(sys.executable)
            else:
                base_path = os.path.dirname(os.path.abspath(__file__))

            if 'refs' not in os.listdir(base_path):
                print("Missing 'refs' directory.")
                return False

            refs_path = os.path.join(base_path, 'refs')
            required_files = ['astmWeights.csv', 'basefileforMRTreports.docx']

            actual_files = os.listdir(refs_path)
            for required in required_files:
                if required not in actual_files:
                    print(f"Missing required file: {required}")
                    success = False

            return success
                    
        def check_folders(folder_directory):
            accept = {'dns', 'soc', 'lambda1050'}
            actual = set(os.listdir(folder_directory))

            # Ensure only the expected 3 entries exist
            if actual != accept:
                return False

            # Ensure all are directories
            for item in accept:
                item_path = os.path.join(folder_directory, item)
                if not os.path.isdir(item_path):
                    return False

            return True
        
        def has_subfolders(directory_path):
            all_subfolders=True
            empty= False
            if len(os.listdir(directory_path))==0:
                empty= True

            for item in os.listdir(directory_path):
                item_path = os.path.join(directory_path, item)
                if os.path.isdir(item_path)==False:
                    all_subfolders=False
                else:
                    pass
            
            return (all_subfolders, empty)
        
        def check_dns(dns_dir):
            success = True
            files = os.listdir(dns_dir)
            
            # Check there is exactly one file
            if len(files) != 1:
                success = False
            else:
                item = files[0]
                item_path = os.path.join(dns_dir, item)

                # Check if it's an Excel file
                if not item.lower().endswith(('.xlsx', '.xls')):
                    success = False
                else:
                    # Load the Excel file
                    dnsbook = pd.read_excel(item_path)
                    if dnsbook.shape[1] < 7 or dnsbook.shape[0] < 2:
                        return False
                    # Check second row matches expected header
                    print(dnsbook.iloc[0, :7].tolist())
                    if dnsbook.iloc[0, :7].tolist() != ['Sample', 'Position', '4.6mrad', '7mrad', '15 mrad', '25 mrad', '46 mrad']:
                        success = False

                    # Check measurement values
                    measurements = dnsbook.iloc[1:, 2:7].values.tolist()
                    for row in measurements:
                        for i in row:
                            if isinstance(i, (int, float)) and not math.isnan(i):
                                continue
                            else:
                                success = False
            return success
        


        def check_soc(soc_dir):
            success=True
            if len(os.listdir(soc_dir))!=1:
                success=False
            for item in os.listdir(soc_dir):
                pre, ext = os.path.splitext(item)
                if ext not in ['.ems', '.txt']:
                    success=False
            return success
            
        def check_lambda1050(lambda_1050_dir):
            expected = ['Baseline', 'Zeroline']
            deg_count = 0
            found = {key: False for key in expected}
            success = True

            for item in os.listdir(lambda_1050_dir):
                pre, ext = os.path.splitext(item)
                if ext.lower() != '.csv':
                    print(f"Invalid file extension in: {item}")
                    return False

                matched = [key for key in expected if key.lower() in pre.lower()]
                if 'deg' in pre.lower():
                    if matched:
                        print(f"File '{item}' mixes 'deg' with another keyword.")
                        return False
                    deg_count += 1
                elif len(matched) == 1:
                    key = matched[0]
                    if found[key]:
                        print(f"Duplicate file for '{key}' found: {item}")
                        return False
                    found[key] = True
                else:
                    print(f"File '{item}' doesn't match any required pattern.")
                    return False

            if not all(found.values()):
                print(f"Missing required file(s): {[k for k, v in found.items() if not v]}")
                success = False
            if deg_count == 0:
                print("No 'deg' file(s) found.")
                success = False

            return success
        
        def check_standard(standard_file):
            success = True

            try:
                lambda_file = pd.ExcelFile(standard_file)
            except Exception as e:
                print(f"Error opening file: {e}")
                return False

            expected_column_a = list(range(2500, 249, -5))  # From 2500 to 250 inclusive

            for sheet_name in lambda_file.sheet_names:
                try:
                    df = lambda_file.parse(sheet_name, header=None)

                    if df.shape[1] < 2:
                        print(f"Sheet '{sheet_name}' has fewer than 2 columns.")
                        success = False
                        continue

                    # Check Column A
                    column_a = df.iloc[:451, 0].tolist()
                    if column_a != expected_column_a:
                        print(f"Column A in sheet '{sheet_name}' does not match the expected descending sequence from 2500 to 250.")
                        success = False

                    # Check Column B
                    column_b = df.iloc[:451, 1]
                    if not column_b.apply(lambda x: isinstance(x, (float, int)) and not pd.isna(x)).all():
                        print(f"Column B in sheet '{sheet_name}' contains non-float/non-NaN values.")
                        success = False

                except Exception as e:
                    print(f"Error processing sheet '{sheet_name}': {e}")
                    success = False

            return success
        

        # each file needs to have deg, Zeroline, or Baseline in the name, but it cant have more than one of the names. 
        # after check folders, has subfolders, we have 3 correct folders, either full of sub directories or empty
        # for the subfolders, check____ should be run on the subfolders within each instrument folder
        # needs to escape if instrument folders are empty 
        # check____ should be able to handle empty subfolders
        # if any of the checks fail, there needs to be a return statement and a message
        


        #discussion = discussion_text.get("1.0", "end-1c")
        main = self.frames["MainPage"]
        sample = self.frames["SamplePage"]
        authreq = self.frames["AuthorRequestorPage"]

        sample_dict = {}
        sample_dict.update({"Manufacturer": sample.manufacturer_entry.get()})
        sample_dict.update({"Sample Type": sample.sample_entry.get()})
        sample_dict.update({"Sample Size": sample.sample_size_entry.get()})
        sample_dict.update({"Lambda Spectrum": main.drop_selected.get()}) 
        sample_dict.update({"Sample Subtype Material": sample.sample_material})

        if(sample_dict["Sample Subtype Material"] == "Other"):
            sample_dict.update({"Sample Subtype Material": sample.sample_subtype_mat_entry.get()})
            sample_dict.update({"Sample Subtype Surface": sample.sample_subtype_surface_entry.get()})
            sample_dict.update({"Sample Subtype Thickness": sample.sample_subtype_thickness_entry.get()})
        else:
            sample_dict.update({"Sample Subtype Surface": sample.sample_subtype_surface_selected.get()})
            sample_dict.update({"Sample Subtype Thickness": sample.sample_subtype_thickness_selected.get()})


        authreq_dict = {}
        authreq_dict.update({"Author Name": authreq.author_name_entry.get()})
        authreq_dict.update({"Author Email": authreq.author_email_entry.get()})
        authreq_dict.update({"Author Phone": authreq.author_phone_entry.get()})

        authreq_dict.update({"Requestor Name": authreq.requestor_name_entry.get()})
        authreq_dict.update({"Requestor Email": authreq.requestor_email_entry.get()})
        authreq_dict.update({"Requestor Phone": authreq.requestor_phone_entry.get()})
        authreq_dict.update({"Requestor Address Street": authreq.requestor_address_street_entry.get()})
        authreq_dict.update({"Requestor Address CSZ": authreq.requestor_address_csz_entry.get()})

        date = datetime.date.today()
        
        # check if key fields have been filled
        #-------------------------------------------------------------------
        if (not hasattr(self, 'data_directory') or self.data_directory is None or # check that key fields are filled out
            not hasattr(self, 'output_dir') or self.output_dir is None or
            not hasattr(main, 'lambda_standard_file') or main.lambda_standard_file.name is None):
            
            msg = "The data directory, or output directory, or lambda standard file has not been selected"
            messagebox.showinfo('Message', msg)
            return
        # check if folder structure is correct
        if check_standard(main.lambda_standard_file.name)==False:
            msg = "The formatting of the lambda standard file is incorrect (the file which contains known reflectivities of reference standards), make sure the formatting meets the guidelines"
            messagebox.showinfo('Message', msg)
            return

        if check_folders(self.data_directory)==False:
            msg = "The data directory format is not correct (make sure data directory has the EXACT subfolders dns, soc, lambda1050)"
            messagebox.showinfo('Message', msg)
            return
        if check_refs()==False:
            msg = "The 'refs' folder is not formatted correctly, make sure refs is in the same directory as the MRT" \
            "program, and it contains the EXACT files: 'astmWeights.csv','basefileforMRTreports.docx'"
            messagebox.showinfo('Message', msg)
            return

        # check if each folder only has subfolders
        empty_count=0
        for folders in os.listdir(self.data_directory):
            if has_subfolders(os.path.join(self.data_directory,folders))[1]==True:
                empty_count+=1
            if has_subfolders(os.path.join(self.data_directory,folders))[0]==False:
                msg = "make sure the subfolders within dns, soc and lambda1050 are subfolders for each sample"
                messagebox.showinfo('Message', msg)
                return
            else:
                pass
        if empty_count==3:
            msg = "The dns, soc, and L1050 folders are empty"
            messagebox.showinfo('Message', msg)
            return
        
        for instrument in os.listdir(self.data_directory):
            instrument_path=os.path.join(self.data_directory,instrument)
            for sample in os.listdir(instrument_path): # this loop does not run if dns, soc, lambda1050 are empty
                sample_path= os.path.join(instrument_path,sample)
                if instrument=='dns':
                    if check_dns(sample_path)==False:
                        msg = "There is an error in the formating of the 'dns' file, its subfolders, or files within the subfolders"
                        messagebox.showinfo('Message', msg)
                        return
                if instrument=='lambda1050':
                    if check_lambda1050(sample_path)==False:
                        msg = "There is an error in the formating of the 'lambda1050' file, its subfolders, or files within the subfolders"
                        messagebox.showinfo('Message', msg)
                        return
                if instrument=='soc':
                    if check_soc(sample_path)==False:
                        msg = "There is an error in the formating of the 'soc' file, its subfolders, or files within the subfolders"
                        messagebox.showinfo('Message', msg)
                        return
        #-------------------------------------------------------------------------

        #new_report = report_classes.Report(sample_dict, authreq_dict, date, self.data_directory, self.output_dir)
        doc_report = word_report.Report2(sample_dict, authreq_dict, date, self.data_directory, self.output_dir)
        meas_data = measurement_classes.ReportData(self.data_directory)
        meas_data.extract_available_data(main.lambda_standard_file.name, sample_dict["Lambda Spectrum"])
        meas_data.report_plots4(self.output_dir)
        doc_report.new_word_doc(meas_data)
        print('Success')


class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)

        #labels
        greeting = tk.Label(self, text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
        data_label = tk.Label(self, text = "Select data directory (parent directory around files for each instrument): ", font=("Roboto", 12))
        lambdas_label = tk.Label(self, text = "Select file of sample standards for Lambda 1050: ", font=("Roboto", 12), justify="left", anchor="w")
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
        #print(self.lambda_standard_file.name+' is <- from def open_lambda_standard_file')
        if self.lambda_standard_file is None:

            return  # Exit the function early to prevent errors
        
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

        self.sample_material = ""
        self.sample_surface = ""
        self.sample_thickness = ""

        #labels
        self.manu_label = tk.Label(self, text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
        self.sample_label = tk.Label(self, text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
        self.sample_size_label = tk.Label(self, text = "Enter Sample Size (nxm): ", font=("Roboto", 12), justify="left", anchor="w")
        self.sample_subtype_label = tk.Label(self, text = "Select Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")

        self.sample_subtype_mat_label = tk.Label(self, text = "Select Material: ", font=("Roboto", 11), justify="right", anchor="e")
        self.sample_subtype_surface_label = tk.Label(self, text = "Select Surface: ", font=("Roboto", 11), justify="right", anchor="e")
        self.sample_subtype_thickness_label = tk.Label(self, text = "Select Thickness: ", font=("Roboto", 11), justify="right", anchor="e")

        self.sample_subtype_mat_entry_label = tk.Label(self, text = "Enter Material: ", font=("Roboto", 11), justify="right", anchor="e")
        self.sample_subtype_surface_entry_label = tk.Label(self, text = "Enter Surface: ", font=("Roboto", 11), justify="right", anchor="e")
        self.sample_subtype_thickness_entry_label = tk.Label(self, text = "Enter Thickness: ", font=("Roboto", 11), justify="right", anchor="e")

        

        spacer1 = tk.Label(self, text="")
        spacer2 = tk.Label(self, text="")

        #entries 
        self.manufacturer_entry = tk.Entry(self)
        self.sample_entry = tk.Entry(self)
        self.subsample_entry = tk.Entry(self)
        self.sample_size_entry = tk.Entry(self)

        self.sample_subtype_mat_entry = tk.Entry(self)
        self.sample_subtype_surface_entry = tk.Entry(self)
        self.sample_subtype_thickness_entry = tk.Entry(self)

        # sample subtype option menu
        self.sample_subtype_mat_selected = tk.StringVar()
        self.sample_subtype_surface_selected = tk.StringVar()
        self.sample_subtype_thickness_selected = tk.StringVar()


        self.sample_subtype_mat_dropdown = tk.OptionMenu(self, self.sample_subtype_mat_selected, "Silvered Glass", "Silver Polymer Film", "Enhanced Aluminum", "Other", "NA", command=self.on_sample_subtype_select)
        self.sample_subtype_mat_selected.set("NA")
        self.sample_subtype_surface_dropdown = tk.OptionMenu(self, self.sample_subtype_surface_selected, "First Surface", "Second Surface", "NA")
        self.sample_subtype_surface_selected.set("NA")
        self.sample_subtype_thickness_dropdown = tk.OptionMenu(self, self.sample_subtype_thickness_selected, "0.95mm", "1.6mm", "3mm", "4mm", "NA")
        self.sample_subtype_thickness_selected.set("NA")




        #label grid placement
        self.manu_label.grid(row=1, column=0, padx=50, sticky=tk.W)
        self.sample_label.grid(row=2, column=0, padx=50, sticky=tk.W)
        self.sample_size_label.grid(row=3, column=0, padx = 50, sticky=tk.W)
        spacer1.grid(row=4, column=0)
        self.sample_subtype_label.grid(row=5, column=0, columnspan=2, padx=50)

        #entry grid placement
        self.manufacturer_entry.grid(row=1, column=1, padx=10)
        self.sample_entry.grid(row=2, column=1, padx=10)
        self.sample_size_entry.grid(row=3, column=1, padx=10)

        self.sample_subtype_mat_label.grid(row=6, column=0)
        self.sample_subtype_surface_label.grid(row=8, column=0)
        self.sample_subtype_thickness_label.grid(row=9, column=0)

        self.sample_subtype_mat_dropdown.grid(row=6, column=1, sticky=tk.W)
        self.sample_subtype_surface_dropdown.grid(row=8, column=1, sticky=tk.W)
        self.sample_subtype_thickness_dropdown.grid(row=9, column=1, sticky=tk.W)

        self.sample_material = self.sample_subtype_mat_selected.get()
        self.sample_surface = self.sample_subtype_surface_selected.get()
        self.sample_thickness = self.sample_subtype_thickness_selected.get()


        switch_window_button = tk.Button(
            self,
            text="Go back to the Main Page",
            command=lambda: self.validation(controller)
            #command=lambda: controller.show_frame("MainPage"),
        )
        spacer2.grid(row=12, column=0)
        switch_window_button.grid(row=13, column=0, columnspan=2)

    def validation(self, controller):
        inputs = []
        inputs.append(self.manufacturer_entry.get())
        inputs.append(self.sample_entry.get())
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
    
    def on_sample_subtype_select(self, controller):
        selected = self.sample_subtype_mat_selected.get()
        if(selected == 'Other'):
            self.sample_subtype_surface_label.grid_forget()
            self.sample_subtype_thickness_dropdown.grid_forget()
            self.sample_subtype_surface_dropdown.grid_forget()
            self.sample_subtype_thickness_dropdown.grid_forget()

            self.sample_subtype_mat_entry_label.grid(row=7, column=0)
            self.sample_subtype_surface_entry_label.grid(row=8, column=0)
            self.sample_subtype_thickness_entry_label.grid(row=9, column=0)

            self.sample_subtype_mat_entry.grid(row=7, column=1)
            self.sample_subtype_surface_entry.grid(row=8, column=1)
            self.sample_subtype_thickness_entry.grid(row=9, column=1)

            self.sample_material = self.sample_subtype_mat_selected.get()

        else:
            self.sample_subtype_mat_entry_label.grid_forget()
            self.sample_subtype_surface_entry_label.grid_forget()
            self.sample_subtype_thickness_entry_label.grid_forget()
            self.sample_subtype_mat_entry.grid_forget()
            self.sample_subtype_surface_entry.grid_forget()
            self.sample_subtype_thickness_entry.grid_forget()

            self.sample_subtype_mat_label.grid(row=6, column=0)
            self.sample_subtype_surface_label.grid(row=8, column=0)
            self.sample_subtype_thickness_label.grid(row=9, column=0)

            self.sample_subtype_surface_dropdown.grid(row=8, column=1, sticky=tk.W)
            self.sample_subtype_thickness_dropdown.grid(row=9, column=1, sticky=tk.W)

            self.sample_material = self.sample_subtype_mat_selected.get()

Char: Pattern = re.compile('[a-z0-9]', re.I)

@dataclass
class FormEntryFormat_dc:
    valid :Pattern = None
    separator :str = None
    marks :list = field(default_factory=list)
    strict :bool = False

    def config(self, ascopy:bool = True, **data):
        c = deepcopy(self) if ascopy else self
        for key in c.__dict__:
            if key in data:
                c.__dict__[key] = data[key]
        return c

class AuthorRequestorPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        label = tk.Label(self, text="Enter Author/Requestor Information", foreground = "white", background='#0079C2', height=1, width = 40, font=("Roboto", 13))
        label.grid(row=0, column=0, columnspan=2)

        #labels
        author_header_label = tk.Label(self, text = "Author Information", font=("Roboto", 14), justify="left", anchor="w")
        requestor_header_label = tk.Label(self, text = "Requestor Information", font=("Roboto", 14), justify="left", anchor="w")

        author_name_label = tk.Label(self, text = "Author Name: ", font=("Roboto", 12), justify="left", anchor="w")
        author_email_label = tk.Label(self, text = "Author Email: ", font=("Roboto", 12), justify="left", anchor="w")
        author_phone_label = tk.Label(self, text = "Author Phone: ", font=("Roboto", 12), justify="left", anchor="w")

        requestor_name_label = tk.Label(self, text = "Requestor Name: ", font=("Roboto", 12), justify="left", anchor="w")
        requestor_email_label = tk.Label(self, text = "Requestor Email: ", font=("Roboto", 12), justify="left", anchor="w")
        requestor_phone_label = tk.Label(self, text = "Requestor Phone: ", font=("Roboto", 12), justify="left", anchor="w")
        requestor_address_label = tk.Label(self, text = "Requestor Address: ", font=("Roboto", 12))
        requestor_address_street_label = tk.Label(self, text = "Requestor Street: ", font=("Roboto", 12), justify="left", anchor="w")
        requestor_address_csz_label = tk.Label(self, text = "Requestor City, State, and Zipcode: ", font=("Roboto", 10), justify="left", anchor="w")

        spacer1 = tk.Label(self, text="")
        spacer2 = tk.Label(self, text="")
        spacer3 = tk.Label(self, text="")
        spacer4 = tk.Label(self, text="")

        #entries 
        self.author_name_entry = tk.Entry(self)
        self.author_email_entry = tk.Entry(self)
        self.author_phone_entry = self.phone_form_field(PhoneFormat)

        self.requestor_name_entry = tk.Entry(self)
        self.requestor_email_entry = tk.Entry(self)
        self.requestor_phone_entry = self.phone_form_field(PhoneFormat)
        self.requestor_address_street_entry = tk.Entry(self)
        self.requestor_address_csz_entry = tk.Entry(self)


        #label grid placement
        author_header_label.grid(row=1, column=0, columnspan=2)
        author_name_label.grid(row=2, column=0, padx=50, sticky=tk.W)
        author_email_label.grid(row=3, column=0, padx=50, sticky=tk.W)
        author_phone_label.grid(row=4, column=0, padx=50, sticky=tk.W)

        spacer1.grid(row=5, column=0)

        requestor_header_label.grid(row=6, column=0, columnspan=2)
        requestor_name_label.grid(row=7, column=0, padx=50, sticky=tk.W)
        requestor_email_label.grid(row=8, column=0, padx=50, sticky=tk.W)
        requestor_phone_label.grid(row=9, column=0, padx=50, sticky=tk.W)

        spacer3.grid(row=10, column=0)
        requestor_address_label.grid(row=11, column=0, columnspan=2)
        requestor_address_street_label.grid(row=12, column=0)
        requestor_address_csz_label.grid(row=13, column=0)

        #entry grid placement
        self.author_name_entry.grid(row=2, column=1, padx=10)
        self.author_email_entry.grid(row=3, column=1, padx=10)
        self.author_phone_entry.grid(row=4, column=1, padx=10)

        self.requestor_name_entry.grid(row=7, column=1, padx=10)
        self.requestor_email_entry.grid(row=8, column=1, padx=10)
        self.requestor_phone_entry.grid(row=9, column=1, padx=10)
        self.requestor_address_street_entry.grid(row=12, column=1, columnspan=2, ipadx=50)
        self.requestor_address_csz_entry.grid(row=13, column=1, columnspan=2, ipadx=50)

        switch_window_button = tk.Button(
            self,
            text="Go back to the Main Page",
            command=lambda: self.validation(controller)
            #command=lambda: controller.show_frame("MainPage"),
        )

        spacer4.grid(row=14, column=0)
        switch_window_button.grid(row=15, column=0, columnspan=2)

    def validation(self, controller):
        inputs = []
        inputs.append(self.author_name_entry.get())
        inputs.append(self.author_email_entry.get())
        inputs.append(self.author_phone_entry.get())

        inputs.append(self.requestor_name_entry.get())
        inputs.append(self.requestor_email_entry.get())
        inputs.append(self.requestor_phone_entry.get())

        empty = 0
        for i in inputs:    
            if len(i) == 0:
                empty = empty + 1
            
        if empty != 0:
            msg = "Spaces cannot be empty"
            messagebox.showinfo('Message', msg)
        elif empty == 0:
            controller.show_frame("MainPage") 
        

    
    def phone_form_field(self, f:FormEntryFormat_dc, **kwargs) -> tk.Entry:
        entry = tk.Entry(self, **kwargs)

        def offset(separator:str, marks:Iterable):
            sep_marks = []
            offset = 0

            for i, sep in enumerate(entry.get()):
                if sep == separator:
                    sep_marks.append(i)

            n = len(sep_marks)
            if n: 
                offset = max(0, marks[n - 1] - sep_marks[-1])

            return offset

        def validate(text):
            return not (f.valid.match(text) is None)

        if f.valid:
            val_cmd = entry.register(validate)
            entry.configure(validate="all", validatecommand=(val_cmd, '%P'))

        def format(event, separator:str, marks:Iterable, strict:bool):
            if event.keysym != 'BackSpace':
                i = entry.index('insert')
                if Char.match(event.char) is None and (i in marks or not strict):
                    event.char = separator
                else:
                    if i + offset(separator, marks) in marks:
                        event.char = f'{separator}{event.char}'
                entry.insert(i, event.char)

                return 'break'
        
        if f.marks and f.separator:
            entry.bind('<Key>', lambda e: format(e, f.separator, f.marks, f.strict))

        return entry

global PhoneFormat 
PhoneFormat = FormEntryFormat_dc(re.compile(r'^(\d{1,3}(-(\d{1,3}(-(\d{1,4})?)?)?)?)?$'), '-', [3, 7], True)




if __name__ == "__main__":
    testObj = windows()
    testObj.mainloop()








# window.mainloop()