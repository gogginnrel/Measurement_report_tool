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

import report_classes
import measurement_classes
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

        new_report = report_classes.Report(sample_dict, authreq_dict, date, self.data_directory, self.output_dir)

        meas_data = measurement_classes.ReportData(self.data_directory)
        meas_data.extract_available_data(main.lambda_standard_file.name, sample_dict["Lambda Spectrum"])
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


        self.sample_subtype_mat_dropdown = tk.OptionMenu(self, self.sample_subtype_mat_selected, "Silvered Glass", "Silver Polymer Film", "Enhanced Aluminum", "Other", command=self.on_sample_subtype_select)
        self.sample_subtype_mat_selected.set("Silvered Glass")
        self.sample_subtype_surface_dropdown = tk.OptionMenu(self, self.sample_subtype_surface_selected, "First Surface", "Second Surface")
        self.sample_subtype_surface_selected.set("First Surface")
        self.sample_subtype_thickness_dropdown = tk.OptionMenu(self, self.sample_subtype_thickness_selected, "0.95mm", "1.6mm", "3mm", "4mm")
        self.sample_subtype_thickness_selected.set("0.95mm")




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
PhoneFormat = FormEntryFormat_dc(re.compile('^(\d{1,3}(-(\d{1,3}(-(\d{1,4})?)?)?)?)?$'      ), '-' , [3, 7], True)




if __name__ == "__main__":
    testObj = windows()
    testObj.mainloop()

    print("WOwee")






# window.mainloop()