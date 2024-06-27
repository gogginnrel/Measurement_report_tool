import tkinter as tk
from MRT_GUI import * 


window = tk.Tk()


greeting = tk.Label(text="Measurement Report Generator", foreground = "white", background='#0079C2', height=2, width = 40, font=("Roboto", 14))
greeting.grid(row=0, column=0, sticky='n')

data_label = tk.Label(text = "Select data directory: ", font=("Roboto", 12), justify="left", anchor="w")
data_button = tk.Button(window, text = "Browse", command=open_directory, justify="right", anchor="w")
data_label.grid(row=1, column=0, pady=10, padx=100)
data_button.grid(row=1, column=0, pady=10)


window.mainloop()