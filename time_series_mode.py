import numpy as np
from matplotlib import pyplot as plt
import os
import measurement_classes
from pathlib import Path

data_directory=r"C:\Users\jgoggin\Desktop\TC 4252025"
output_dir=r"C:\Users\jgoggin\Desktop"
plot_folder = os.path.join(output_dir, "TC Matt")
os.makedirs(plot_folder, exist_ok=True)

data={}

#initialize dictionary for data to land
for date in os.listdir(data_directory):
    date_dir=os.path.join(data_directory,date)
    data[date]={}
    for instrument in os.listdir(date_dir):
        instrument_dir=os.path.join(date_dir, instrument)
        data[date][instrument]={}
        if instrument!='soc':
            for sample in os.listdir(instrument_dir):
                sample_no_type=sample.split('.')[0]
                data[date][instrument][sample_no_type]={}
        else: # Cases: its empty, its in txtFiles, or its not empty and not in textfiels
            if os.listdir(instrument_dir): # if the directory is not empty
                soc_dir=os.path.join(instrument_dir, 'txtFiles')
                if os.path.isdir(soc_dir): # if txtFiles exists
                    for sample in os.listdir(soc_dir):
                        sample_no_type=sample.split('.')[0]
                        data[date][instrument][sample_no_type]={}
                else: #otherwise
                    for sample in os.listdir(instrument_dir):
                        sample_no_type=sample.split('.')[0]
                        data[date][instrument][sample_no_type]={}
            else:
                pass # do nothing if its empty

# populate dictionaries from report_data class

for date in os.listdir(data_directory):
    date_dir=Path(os.path.join(data_directory,date))
    meas_data= measurement_classes.ReportData(date_dir)
    meas_data.extract_available_data(lambda_standard_file=r"C:\Users\jgoggin\OneDrive - NREL\ForMilo\2024_standards_new_refs.xlsx", lambda_spectrum='4mm G04009 New Scan')
    for sample in meas_data.sample_dict: 
        if meas_data.sample_dict.get(sample, {}).get('dns_data') is not None:

            data[date]['dns'][sample]['mrad7mean']=meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['mrad7mean']
            data[date]['dns'][sample]['mrad7unc']=meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['uncertainty7']
            data[date]['dns'][sample]['specularity']=np.mean(meas_data.sample_dict[sample]['dns_data'].data_dict.sigma_arr)
            data[date]['dns'][sample]['specularity_unc']=meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['sig_uncertainty']
            data[date]['dns'][sample]['dns_data']=meas_data.sample_dict[sample]['dns_data'].data_dict.dns_data
        if meas_data.sample_dict.get(sample, {}).get('soc_data') is not None:
            data[date]['soc'][sample]['SOC_hemi_SWV']=meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['avg']
            data[date]['soc'][sample]['SOC_hemi_unc']=meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['uncertainty']
            data[date]['soc'][sample]['SOC_diff_SWV']=meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['avg']
            data[date]['soc'][sample]['SOC_diff_SWV_unc']=meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['uncertainty']
            data[date]['soc'][sample]['SOC_data']= [meas_data.sample_dict[sample]['soc_data'].data_dict.bandaverage[band]['totav'] for band in meas_data.sample_dict[sample]['soc_data'].data_dict.specbands]
        if meas_data.sample_dict.get(sample, {}).get('lambda_data') is not None:
            data[date]['lambda1050'][sample]['lambda1050_hemi_SWV']=meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['avg']
            data[date]['lambda1050'][sample]['lambda1050_hemi_SWV_unc']=meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['uncertainty']
            data[date]['lambda1050'][sample]['lambda1050_scans']=meas_data.sample_dict[sample]['lambda_data'].data_dict.averaged_deg



"""
dns_values = [(data[date]['dns']['moda-3mm-in-1-41 report']['dns_data'], date) for date in data]  # Extract dns_data
sorted_dns_values= sorted(dns_values, key=lambda x: int(x[1].replace('hrs', '')))
aperture=meas_data.sample_dict['moda-3mm-in-1-33 report']['dns_data'].data_dict.non_zero_ap

leg=[]
plt.figure()
for hours in sorted_dns_values:
    plt.scatter(aperture, hours[0], marker='+')
    leg.append(hours[1])

if leg:
    plt.legend(leg)
plt.xlim(0,25)
plt.ylim(0,100)
plt.xlabel('Aperture angle')
plt.ylabel('Mean % Reflectance')
plt.xticks([0,5,10,15,20,25])
#plt.show()

# use if .get is not none


L1050_SWV_overtime = [(data[date]['lambda1050']['moda-3mm-in-1-36 report']['lambda1050_hemi_SWV'], date) for date in data]  # Extract dns_data

sorted_L1050_values= sorted(L1050_SWV_overtime, key=lambda x: int(x[1].replace('hrs', '')))


plt.figure()
for hours in sorted_L1050_values:
    plt.scatter(hours[1], hours[0], marker='+')
    
plt.xlim(0, 2000)
plt.ylim(0,100)
plt.xlabel('Aging time (hours)')
plt.ylabel('Mean % Reflectance')
plt.close()
#plt.show()
# specularity overtime
# L1050 reflectivity overtime
# soc overtime 
# numbers overtime
"""
# data[date][instrument][sample][specific thing]

#------------------------------------------------------------------------------- data filter


#-----------------------------
instrument = 'lambda1050'  # Replace with actual instrument key

# adds all samples 'set' reduces the the entries to unique entries
samples = set(sample for date in data for sample in data[date].get(instrument, {}))

# Plot for each sample
for sample in samples:
    # Extract (date, lambda1050_hemi_SWV) pairs
    L1050_SWV_overtime = [
        (date, data[date][instrument][sample]['lambda1050_hemi_SWV'])
        for date in data if sample in data[date].get(instrument, {})
    ]

    if not L1050_SWV_overtime:
        print(f"No data available for sample {sample}")
        continue

    # Sort data by date (assuming date is a string representing hours like '123hrs')
    L1050_SWV_overtime.sort(key=lambda x: int(x[0].replace('hrs', '')))

    # Separate dates and values for plotting
    dates, values = zip(*L1050_SWV_overtime)
    include_sealed=True


    # Plot the data
    plt.figure()
    plt.plot(dates, values, marker='o', label=f'{sample}')
        
    plt.xlabel('Temperature Cycling Aging Time (hours)')
    plt.ylabel('Solar Weighted Hemispherical Reflectance (%)')
    plt.ylim(80,86)
    plt.title(f'Sample: {sample} - Instrument: {instrument}')
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    file_name=sample + ' L1050 SWV'
    file_path = os.path.join(plot_folder, file_name)
    plt.savefig(file_path)
    # Display the plot
    #plt.show()
    plt.close()


#------------------------------------------------------- scans plot 
for sample in samples:
    # Extract (date, lambda1050_hemi_SWV) pairs
    L1050_scans_overtime = [
        (date, data[date][instrument][sample]['lambda1050_scans'])
        for date in data if sample in data[date].get(instrument, {})
    ]

    if not L1050_scans_overtime:
        print(f"No data available for sample {sample}")
        continue

    # Sort data by date (assuming date is a string representing hours like '123hrs')
    plt.figure()
    L1050_scans_overtime.sort(key=lambda x: int(x[0].replace('hrs', '')))

    for scans in L1050_scans_overtime:

        xdata=np.linspace(2500,250,endpoint=True,num=451)
        if scans[0]=='0hrs':
            plt.plot(xdata, scans[1], label='Unaged Average')
        else:
            plt.plot(xdata, scans[1], label=f'{scans[0]}')
    # Separate dates and values for plotting
    #dates, values = zip(*L1050_SWV_overtime)

    # Plot the data
    
    plt.xlabel('Wavelength [nm]')
    plt.ylabel('Reflectivity (%)')
    plt.title(f'Sample: {sample} - Instrument: {instrument}')
    plt.xticks(rotation=45)
    plt.xlim(250,2500)
    plt.ylim(0,100)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    file_name=sample + ' L1050 scans'
    file_path = os.path.join(plot_folder, file_name)
    plt.savefig(file_path)
    # Display the plot
    #plt.show()
    plt.close()
#-------------------------------------------------------------------- SOC SWV plot
instrument = 'soc'  # Replace with actual instrument key

# adds all samples 'set' reduces the the entries to unique entries
samples = set(sample for date in data for sample in data[date].get(instrument, {}))

# Plot for each sample
for sample in samples:
    # Extract (date, lambda1050_hemi_SWV) pairs
    SOC_SWV_overtime = [
        (date, data[date][instrument][sample]['SOC_hemi_SWV'])
        for date in data if sample in data[date].get(instrument, {})
    ]

    if not SOC_SWV_overtime:
        print(f"No data available for sample {sample}")
        continue

    # Sort data by date (assuming date is a string representing hours like '123hrs')
    SOC_SWV_overtime.sort(key=lambda x: int(x[0].replace('hrs', '')))

    # Separate dates and values for plotting
    dates, values = zip(*SOC_SWV_overtime)

    # Plot the data
    plt.figure()
    plt.plot(dates, values, marker='o', label=f'{sample}')
    plt.xlabel('Damp Heat Aging time (hours)')
    plt.ylabel('Solar Weighted Hemispherical Reflectance (%)')
    plt.title(f'Sample: {sample} - Instrument: {instrument}')
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    file_name=sample + ' SOC SWV'
    file_path = os.path.join(plot_folder, file_name)
    plt.savefig(file_path)
    # Display the plot
    #plt.show()
    plt.close()
#--------------------------------------------------------------- soc spectrum
bands = [(335+380)/2, (400+540)/2, (480+600)/2, (590+720)/2, (700+1100)/2, (1000+1700)/2, (1700+2500)/2]

for sample in samples:
    # Extract (date, lambda1050_hemi_SWV) pairs
    SOC_scans_overtime = [
        (date, data[date][instrument][sample]['SOC_data'])
        for date in data if sample in data[date].get(instrument, {})
    ]

    if not SOC_scans_overtime:
        print(f"No data available for sample {sample}")
        continue

    # Sort data by date (assuming date is a string representing hours like '123hrs')
    plt.figure()
    SOC_scans_overtime.sort(key=lambda x: int(x[0].replace('hrs', '')))

    for scans in SOC_scans_overtime:

        #xdata=np.linspace(2500,250,endpoint=True,num=451)
        
        plt.plot(bands, scans[1], label=f'{scans[0]}')
    # Separate dates and values for plotting
    #dates, values = zip(*L1050_SWV_overtime)

    # Plot the data
    
    plt.xlabel('Wavelength [nm]')
    plt.ylabel('Reflectivity (%)')
    plt.title(f'Sample: {sample} - Instrument: {instrument}')
    plt.xticks(rotation=45)
    plt.xlim(250,2500)
    plt.ylim(0,100)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    file_name=sample + ' SOC scans'
    file_path = os.path.join(plot_folder, file_name)
    plt.savefig(file_path)
    # Display the plot
    #plt.show()
    plt.close()

#------------------------------------------------------------------ dns specularity overtime

instrument = 'dns'  # Replace with actual instrument key

# adds all samples 'set' reduces the the entries to unique entries
samples = set(sample for date in data for sample in data[date].get(instrument, {}))

# Plot for each sample
for sample in samples:
    # Extract (date, lambda1050_hemi_SWV) pairs
    dns_spec_overtime = [
        (date, data[date][instrument][sample]['specularity'])
        for date in data if sample in data[date].get(instrument, {})
    ]

    if not dns_spec_overtime:
        print(f"No data available for sample {sample}")
        continue

    # Sort data by date (assuming date is a string representing hours like '123hrs')
    dns_spec_overtime.sort(key=lambda x: int(x[0].replace('hrs', '')))

    # Separate dates and values for plotting
    dates, values = zip(*dns_spec_overtime)

    # Plot the data
    plt.figure()
    plt.plot(dates, values, marker='o', label=f'{sample}')
    plt.ylim(0,2.5)
    plt.xlabel('Damp heat Aging time (hours)')
    plt.ylabel('specularity (mrad)')
    plt.title(f'Sample: {sample} - Instrument: {instrument}')
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    file_name=sample + ' dns spec'
    file_path = os.path.join(plot_folder, file_name)
    plt.savefig(file_path)
    # Display the plot
    #plt.show()
    #plt.close()