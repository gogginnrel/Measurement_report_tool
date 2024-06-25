import pandas as pd
import pathlib
import configuration as cf
import os
# What does SOC dataframe look like


rootPath = pathlib.Path("C:/Users/tfarrell/OneDrive - NREL/BSE lifetime/Test Data/Test_1_Isothermal/Gen1/Ivanpah/Initial/SOC/txtFiles/test.txt")


with open(rootPath) as f:
    lines = f.readlines()

print(lines)






