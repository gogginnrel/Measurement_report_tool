import tkinter as tkinter
from tkinter import ttk, filedialog
from tkinter.filedialog import askopenfile

def open_directory():
    data_dir = filedialog.askdirectory() 
    return data_dir
