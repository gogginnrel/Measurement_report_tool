import tkinter as tk
from MRT_GUI import * 


window = tk.Tk()



greeting = tk.Label(text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
greeting.grid(row=0, column=0, sticky='n', columnspan=2)

data_label = tk.Label(text = "Select data directory: ", font=("Roboto", 12), justify="left", anchor="w")
data_button = tk.Button(window, command=open_directory, text = "Browse", font=("Roboto", 12))
data_label.grid(row=1, column=0, pady=10, padx=100)
data_button.grid(row=1, column=1, pady=10)

srs_label = tk.Label(text = "Select SRS File: ", font=("Roboto", 12), justify="left", anchor="w")
srs_button = tk.Button(window, command=open_file, text = "Browse", font=("Roboto", 12))
srs_label.grid(row=2, column=0, pady=10, padx=100)
srs_button.grid(row=2, column=1, pady=10)

manu_label = tk.Label(text = "Enter Manufacturer: ", font=("Roboto", 12), justify="left", anchor="w")
manu_label.grid(row=3, column=0)
manufacturer_text = tk.Text(window, height=1, width=20)
manufacturer_text.grid(row=3, column=1, padx=10)

sample_label = tk.Label(text = "Enter Sample Type: ", font=("Roboto", 12), justify="left", anchor="w")
sample_label.grid(row=4, column=0)
sample_text = tk.Text(window, height=1, width=20)
sample_text.grid(row=4, column=1, padx=10)

subsample_label = tk.Label(text = "Enter Sample Subtype: ", font=("Roboto", 12), justify="left", anchor="w")
subsample_label.grid(row=5, column=0)
subsample_text = tk.Text(window, height=1, width=20)
subsample_text.grid(row=5, column=1, padx=10)

spacer1 = tk.Label(window, text="")
spacer1.grid(row=6, column=0)

discussion_label = tk.Label(text = "Write Discussion: ", font=("Roboto", 12), justify="left", anchor="w")
discussion_label.grid(row=7, column=0)
discussion_text = tk.Text(window, wrap=tk.WORD, height=20, width=60)
discussion_text.grid(row=8, column=0, columnspan=2, padx=10)


spacer2 = tk.Label(window, text="")
spacer2.grid(row=9, column=0)

generate_report_button = tk.Button(window, command= lambda: generate_report(manufacturer_text, sample_text, subsample_text, discussion_text), text = "GENERATE REPORT", font=("Roboto", 12), foreground="white", background='#50C878')
generate_report_button.grid(row=10, column=0, columnspan=2)

spacer3 = tk.Label(window, text="")
spacer3.grid(row=11, column=0)


window.mainloop()