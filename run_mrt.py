import tkinter as tk
from MRT_GUI import * 


window = tk.Tk()

#labels
greeting = tk.Label(text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
data_label = tk.Label(text = "Select data directory: ", font=("Roboto", 12))
srs_label = tk.Label(text = "Select SRS File: ", font=("Roboto", 12), justify="left", anchor="w")
report_identifier_label = tk.Label(text = "Report Identifier Inputs", font=("Roboto", 12), justify="left", anchor="w")
manu_label = tk.Label(text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
sample_label = tk.Label(text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
subsample_label = tk.Label(text = "Enter Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")
header_label = tk.Label(text = "Header Inputs", font=("Roboto", 12), justify="left", anchor="w")
name_label = tk.Label(text = "Name: ", font=("Roboto", 12), justify="left", anchor="w")
email_label = tk.Label(text = "Email: ", font=("Roboto", 12), justify="left", anchor="w")
discussion_label = tk.Label(text = "Write Discussion: ", font=("Roboto", 12), justify="left", anchor="w")

spacer1 = tk.Label(window, text="")
spacer2 = tk.Label(window, text="")
spacer3 = tk.Label(window, text="")



#buttons
data_button = tk.Button(window, command=open_directory, text = "Browse", font=("Roboto", 12))
srs_button = tk.Button(window, command=open_file, text = "Browse", font=("Roboto", 12))
generate_report_button = tk.Button(window, command= lambda: generate_report(manufacturer_text, sample_text, subsample_text, discussion_text, name_text, email_text), text = "GENERATE REPORT", font=("Roboto", 12), foreground="white", background='#50C878')


#text
manufacturer_text = tk.Text(window, height=1, width=20)
sample_text = tk.Text(window, height=1, width=20)
subsample_text = tk.Text(window, height=1, width=20)
name_text = tk.Text(window, height=1, width=20)
email_text = tk.Text(window, height=1, width=20)
discussion_text = tk.Text(window, wrap=tk.WORD, height=20, width=60)


#grid layout
greeting.grid(row=0, column=0, sticky='n', columnspan=2)
data_label.grid(row=1, column=0, pady=10, padx=50, sticky=tk.W)
data_button.grid(row=1, column=1, pady=10)
srs_label.grid(row=2, column=0, pady=10, padx=50, sticky=tk.W)
srs_button.grid(row=2, column=1, pady=10)
report_identifier_label.grid(row=3, column=0, columnspan=2, pady=10)
manu_label.grid(row=4, column=0, padx=50, sticky=tk.W)
manufacturer_text.grid(row=4, column=1, padx=10)
sample_label.grid(row=5, column=0, padx=50, sticky=tk.W)
sample_text.grid(row=5, column=1, padx=10)
subsample_label.grid(row=6, column=0, padx=50, sticky=tk.W)
subsample_text.grid(row=6, column=1, padx=10)
spacer1.grid(row=7, column=0)
header_label.grid(row=8, column=0, columnspan=2, pady=10)
name_label.grid(row=9, column=0, padx=50, sticky=tk.W)
name_text.grid(row=9, column=1, padx=10)
email_label.grid(row=10, column=0, padx=50, sticky=tk.W)
email_text.grid(row=10, column=1, padx=10)
spacer1.grid(row=11, column=0)
discussion_label.grid(row=12, column=0, columnspan=2)
discussion_text.grid(row=13, column=0, columnspan=2, padx=10)
spacer2.grid(row=14, column=0)
generate_report_button.grid(row=15, column=0, columnspan=2)
spacer3.grid(row=16, column=0)

window.mainloop()