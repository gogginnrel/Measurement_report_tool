def report_plots2(self, output_dir):
        dns_all=[]
        soc_all=[]
        lambda_all=[]
        for sample in self.sample_dict: # use this loop to construct average overall averaged figure
            sample_data = self.sample_dict[sample]
            title_str = sample
            if self.soc_flag and self.dns_flag and self.lambda_flag:
                bands = [(335+380)/2, (400+540)/2, (480+600)/2, (590+720)/2, (700+1100)/2, (1000+1700)/2, (1700+2500)/2]
                
                dnsY=sample_data['dns_data'].data_dict.dns_data
                dns_all.append(dnsY)
                dnsX = []
                for item in dnsY:
                    dnsX.append(660)
                #------------------------ reflectance figure for each sample
                plt.figure()
                plt.scatter(dnsX,dnsY, marker='+', color='r', zorder=3)
                soc_dat=[sample_data['soc_data'].data_dict.bandaverage[band]['totav'] for band in sample_data['soc_data'].data_dict.specbands]
                #soc_dat_corr=[sample_data['soc_data'].data_dict.correction[band]['tot_cor'] for band in sample_data['soc_data'].data_dict.specbands]
                plt.scatter(bands, soc_dat, color='black')
                soc_all.append(soc_dat)
                lambda_all.append(sample_data['lambda_data'].data_dict.averaged_deg)
                plt.plot(sample_data['lambda_data'].spectrum, sample_data['lambda_data'].data_dict.averaged_deg)
                plt.xlabel('Wavelength band [nm]')
                plt.ylabel('Mean % Reflectance')
                plt.xlim(250,2500)
                plt.ylim(0,100)
                plt.legend(['DNS Data','SOC Data', 'L1050 Data'])# L1050 is last again, DNS is first 
                plt.grid()
                plt.title(title_str + ' Reflectance')
                #plt.show()
                #--------------------------- trying to put the plot into a reasonable place in the dictionary
                output_directory = output_dir  # Directory where you want to save the file
                file_name = title_str+" Reflectance.png"         # Desired title and file name
                file_path = os.path.join(output_directory, file_name)
                plt.savefig(file_path)
                self.sample_dict[sample]['reflectance_plot_path']= file_path
                #------------------------------------------------------------- Plot the fitted specularity function
                x_data = np.linspace(0, 50, 100)
                # Assuming rhoIn and self.sigma are already defined
                rhoIn_max = max(sample_data['dns_data'].data_dict.dns_data)
                # Define the function for rhoGauss
                rhoGauss = lambda aperture: np.mean(sample_data['dns_data'].data_dict.rho_arr) * (1 - np.exp(-(aperture / (math.sqrt(2) * np.mean(sample_data['dns_data'].data_dict.sigma_arr)))**2)) 
                # Apply the function to the x_data array
                y_data = np.array([rhoGauss(aperture) for aperture in x_data])
                #--------------------------------------------------------------
                plt.figure()
                plt.plot(x_data, y_data)
                plt.scatter(sample_data['dns_data'].data_dict.non_zero_ap, sample_data['dns_data'].data_dict.dns_data, marker='+', color='red')
                plt.xlim(0,25)
                plt.ylim(0,100)
                plt.xlabel('Aperture angle')
                plt.ylabel('Mean % Reflectance')
                plt.xticks([0,5,10,15,20,25,30,35,40,45,50])
                plt.legend(['Fitted line [1-Gaussian(σ)]','DNS Data'])
                plt.title(title_str+' Specularity')
                plt.grid()

                #--------------------------- trying to put the plot into a reasonable place in the dictionary
                output_directory = output_dir  # Directory where you want to save the file
                file_name = title_str+"Specularity.png"         # Desired title and file name
                file_path = os.path.join(output_directory, file_name)
                plt.savefig(file_path)
                self.sample_dict[sample]['specularity_plot_path']= file_path
                #plt.show()

        # Create overall averaged plot across all samples. This does not need to be within the for loop but I am doing it to store this 
        # with the other plots for each sample
        averaged_dns = [sum(elements) / len(elements) for elements in zip(*dns_all)]
        averaged_soc = [sum(elements) / len(elements) for elements in zip(*soc_all)]
        averaged_lambda= [sum(elements) / len(elements) for elements in zip(*lambda_all)]

        #------------------------------------------------------ saving the average file
        for sample in self.sample_dict:
            output_directory = output_dir  # Directory where you want to save the file
            file_name = "Averaged Plot.png"         # Desired title and file name
            file_path = os.path.join(output_directory, file_name)
            plt.figure()
            plt.scatter(dnsX,averaged_dns, marker='+', color='r', zorder=3)
            plt.scatter(bands,averaged_soc, color='black')
            plt.plot(sample_data['lambda_data'].spectrum, averaged_lambda)
            plt.xlabel('Wavelength band [nm]')
            plt.ylabel('Mean % Reflectance')
            plt.xlim(250,2500)
            plt.ylim(0,100)
            plt.legend(['DNS Data','SOC Data','L1050 Data']) # L1050 is last, DNS data is first, SOC middle
            plt.title('Averaged Plot Across Samples')
            plt.grid()
            plt.savefig(file_path)
            self.sample_dict[sample]['averaged_plot_path']= file_path
#_____________________________________________________________________________________________________
    def report_plots3(self, output_dir):
        dns_all=[]
        soc_all=[]
        lambda_all=[]
        for sample in self.sample_dict: # use this loop to construct average overall averaged figure
            sample_data = self.sample_dict[sample]
            title_str = sample

            if self.soc_flag and self.dns_flag and self.lambda_flag:
                plot_folder = os.path.join(output_dir, "Plot Folder")
                os.makedirs(plot_folder, exist_ok=True)
                deg_file_folder= os.path.join(output_dir, "Deg Files from L1050 Folder")
                os.makedirs(deg_file_folder, exist_ok=True)

                bands = [(335+380)/2, (400+540)/2, (480+600)/2, (590+720)/2, (700+1100)/2, (1000+1700)/2, (1700+2500)/2]
                
                plt.figure()
                plt.xlabel('Wavelength band [nm]')
                plt.ylabel('Mean % Reflectance')
                plt.xlim(250,2500)
                plt.ylim(0,100)
                plt.grid()
                plt.title(title_str + ' Reflectance')
                leg=[]
                if self.sample_dict.get(sample, {}).get('dns_data') is not None and self.dns_flag:

                    dnsY=sample_data['dns_data'].data_dict.dns_data
                    dns_all.append(dnsY)
                    dnsX = []
                    for item in dnsY:
                        dnsX.append(660)
                    plt.scatter(dnsX,dnsY, marker='+', color='r', zorder=3)
                    leg.append('DNS Data')
                if self.sample_dict.get(sample, {}).get('soc_data') is not None and self.soc_flag:

                    soc_dat=[sample_data['soc_data'].data_dict.bandaverage[band]['totav'] for band in sample_data['soc_data'].data_dict.specbands]
                    #soc_dat_corr=[sample_data['soc_data'].data_dict.correction[band]['tot_cor'] for band in sample_data['soc_data'].data_dict.specbands]
                    plt.scatter(bands, soc_dat, color='black')
                    soc_all.append(soc_dat)
                    leg.append('SOC Data')

                if self.sample_dict.get(sample, {}).get('lambda_data') is not None and self.lambda_flag:
                    lambda_all.append(sample_data['lambda_data'].data_dict.averaged_deg)
                    plt.plot(sample_data['lambda_data'].spectrum, sample_data['lambda_data'].data_dict.averaged_deg)
                    leg.append('Lambda Data')
                    
                    data = sample_data['lambda_data'].data_dict.all_degs  

                    # Create column names dynamically
                    columns = [f"Column{i+1}" for i in range(len(data))]

                    # Transpose and create DataFrame
                    deg_frame = pd.DataFrame(list(zip(*data)), columns=columns)

                    output_directory = deg_file_folder  # Directory where you want to save the file
                    file_name = title_str+" deg file.xlsx"         # Desired title and file name
                    file_path = os.path.join(output_directory, file_name)
                    # Save to Excel
                    deg_frame.to_excel(file_path, index=False, engine="xlsxwriter")

                if leg:
                    plt.legend(leg)
                
                output_directory = plot_folder  # Directory where you want to save the file
                file_name = title_str+" Reflectance.png"         # Desired title and file name
                file_path = os.path.join(output_directory, file_name)
                plt.savefig(file_path)
                self.sample_dict[sample]['reflectance_plot_path']= file_path
                #------------------------------------------------------------- Plot the fitted specularity function
                if self.sample_dict.get(sample, {}).get('dns_data') is not None:
                    
                    x_data = np.linspace(0, 50, 100)
                    # Assuming rhoIn and self.sigma are already defined
                    #rhoIn_max = max(sample_data['dns_data'].data_dict.dns_data)
                    # Define the function for rhoGauss
                    rhoGauss = lambda aperture: np.mean(sample_data['dns_data'].data_dict.rho_arr) * (1 - np.exp(-(aperture / (math.sqrt(2) * np.mean(sample_data['dns_data'].data_dict.sigma_arr)))**2)) 
                    # Apply the function to the x_data array
                    y_data = np.array([rhoGauss(aperture) for aperture in x_data])
                    #--------------------------------------------------------------
                    plt.figure()
                    plt.plot(x_data, y_data)
                    plt.scatter(sample_data['dns_data'].data_dict.non_zero_ap, sample_data['dns_data'].data_dict.dns_data, marker='+', color='red')
                    plt.xlim(0,25)
                    plt.ylim(0,100)
                    plt.xlabel('Aperture angle')
                    plt.ylabel('Mean % Reflectance')
                    plt.xticks([0,5,10,15,20,25,30,35,40,45,50])
                    plt.legend(['Fitted line [1-Gaussian(σ)]','DNS Data'])
                    plt.title(title_str+' Specularity')
                    plt.grid()

                    #--------------------------- trying to put the plot into a reasonable place in the dictionary
                    output_directory = plot_folder  # Directory where you want to save the file
                    file_name = title_str+"Specularity.png"         # Desired title and file name
                    file_path = os.path.join(output_directory, file_name)
                    plt.savefig(file_path)
                    self.sample_dict[sample]['specularity_plot_path']= file_path


        # Create overall averaged plot across all samples. This does not need to be within the for loop but I am doing it to store this 
        # with the other plots for each sample
        #averaged_dns = [sum(elements) / len(elements) for elements in zip(*dns_all)]
        averaged_soc = [sum(elements) / len(elements) for elements in zip(*soc_all)]
        averaged_lambda= [sum(elements) / len(elements) for elements in zip(*lambda_all)]

        #------------------------------------------------------ saving the average file
        for sample in self.sample_dict:
            output_directory = plot_folder  # Directory where you want to save the file
            file_name = "Averaged Plot.png"         # Desired title and file name
            file_path = os.path.join(output_directory, file_name)
            plt.figure()
            #plt.scatter(dnsX,averaged_dns, marker='+', color='r', zorder=3)
            plt.scatter(bands,averaged_soc, color='black')
            plt.plot(sample_data['lambda_data'].spectrum, averaged_lambda)
            plt.xlabel('Wavelength band [nm]')
            plt.ylabel('Mean % Reflectance')
            plt.xlim(250,2500)
            plt.ylim(0,100)
            plt.legend(['SOC Data','L1050 Data']) # L1050 is last, DNS data is first, SOC middle
            plt.title('Averaged Plot Across Samples')
            plt.grid()
            plt.savefig(file_path)
            self.sample_dict[sample]['averaged_plot_path']= file_path