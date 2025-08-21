import numpy as np
import math
import os
from pathlib import PureWindowsPath as pw
from docx import Document
from docx.shared import Inches
import matplotlib.pyplot as plt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from natsort import natsorted
import sys

class Report2:
    def __init__(self, sample_dict, authreq_dict, datetime_obj, data_loc, output_dir):
        self.abbrvs = {'front-surface aluminum': 'FSAl', 'secondary-surface silver': 'SSAg', 'polymer-silver': 'PAg'}
        self.manufacturer = sample_dict["Manufacturer"]
        self.sample_type = sample_dict["Sample Type"]
        self.sample_subtype_material = sample_dict["Sample Subtype Material"]
        self.sample_subtype_surface = sample_dict["Sample Subtype Surface"]
        self.sample_subtype_thickness = sample_dict["Sample Subtype Thickness"]
        #self.sample_abbr = self.abbrvs[self.sample_subtype]
        self.author = authreq_dict["Author Name"]
        self.author_email = authreq_dict["Author Email"]
        self.author_phone = authreq_dict["Author Phone"]
        self.requestor = authreq_dict["Requestor Name"]
        self.requestor_email = authreq_dict["Requestor Email"]
        self.requestor_phone = authreq_dict["Requestor Phone"]
        self.requestor_address_street = authreq_dict["Requestor Address Street"]
        self.requestor_address_csz = authreq_dict["Requestor Address CSZ"]
        self.date_str = str(datetime_obj)
        self.data_directory = data_loc
        self.output_dir = output_dir
        self.file_title = self.date_str + '_' + self.manufacturer + '_' + self.sample_subtype_material + self.sample_subtype_surface + self.sample_subtype_thickness
        #self.discussion_text = discussion
        self.reportid = "00001"
    def new_word_doc(self, meas_data):
        def get_relative_path(relative_path):
            """ Get absolute path to a resource, works in both script and PyInstaller .exe """
            if getattr(sys, 'frozen', False):
                # If running as an executable
                print('.exe is being used')
                base_path = os.path.dirname(sys.executable)
                print(os.path.join(base_path, relative_path), 'this is the path sent to .readcsv')
                return os.path.join(base_path, relative_path)
            else:
                # If running as a script
                base_path = os.path.dirname(os.path.abspath(__file__))
                return os.path.join(base_path, relative_path)
            
        current_dir = os.getcwd()
        base_doc_path=get_relative_path("refs/basefileforMRTreports.docx")
        #base_doc_path= r"C:\Users\jgoggin\Desktop\basefileforMRTreports.docx"

        doc = Document(base_doc_path)

        #--------------------------------------------- insert text
        self.insert_line(doc,'[Requestor]', self.manufacturer)
        self.insert_line(doc,'[Prepared_by]', self.author)
        self.insert_line(doc,'[Author_Email]', self.author_email)
        self.insert_line(doc,'[Author_Phone]', self.author_phone)
        self.insert_line(doc,'[Requestor_Email]', self.requestor_email)
        self.insert_line(doc,'[Requestor_Phone]', self.requestor_phone)
        self.insert_line(doc,'[Requestor_Street]', self.requestor_address_street)
        self.insert_line(doc,'[Requestor_Csz]', self.requestor_address_csz)
        self.insert_line(doc,'[Date]', self.date_str)
        #---------------------------------------------------- Insert table and graph formatting
        #self.insert_formatting(doc, meas_data,"[Individual_Graphs]")
        self.insert_formatting2(doc, meas_data,"[Individual_Graphs]")

        #---------------------------------------------------- Inserting graphs into formatting

        
        for sample in meas_data.sample_dict:
            graph_path_ref= meas_data.sample_dict[sample]['reflectance_plot_path']
            self.insert_graph(doc, "[" + sample + "ref]", graph_path_ref)

            if meas_data.sample_dict.get(sample, {}).get('dns_data') is not None:
                graph_path_spec= meas_data.sample_dict[sample]['specularity_plot_path'] # needs another if
                self.insert_graph(doc, "[" + sample + "spec]", graph_path_spec)
            else:
                pass

        graph_path=meas_data.sample_dict[sample]['averaged_plot_path']
        self.insert_graph(doc, "[Averaged_Graph]", graph_path)

        # Save the new document
        new_doc_path = os.path.join(self.output_dir, "new_report.docx")
        doc.save(new_doc_path)

    def insert_graph(self, doc, placeholder, graph_path):
        for paragraph in doc.paragraphs:
            if placeholder in paragraph.text:
                # Replace the placeholder text with the picture
                paragraph.text=" "  # Clear the placeholder text
                #picture_line= paragraph.insert_paragraph_before()
                run = paragraph.add_run()
                run.add_picture(graph_path, width=Inches(5))
                #picture_line.alignment= WD_ALIGN_PARAGRAPH.CENTER
                break

    def insert_line(self, doc, placeholder, fill_in):
        for paragraph in doc.paragraphs:
            if placeholder in paragraph.text:
                # Replace the placeholder text
                paragraph.text = paragraph.text.replace(placeholder, fill_in)
        
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        if placeholder in paragraph.text:
                            paragraph.text = paragraph.text.replace(placeholder, fill_in)
    def insert_formatting(self, doc, meas_data, place_holder):
        """
        Create a table with sample data and averages, inserting it at the placeholder in the document.

        Args:
            doc: The document object where the table should be inserted.
            placeholder: The location in the document where the table should replace or be added.
            meas_data: An object containing the sample data in sample_dict.
        """
        # Define the column labels
        column_labels = ['Sample ID', 'SWR Hemi L1050', 'SWR Hemi SOC', 'Specular Ref at 7.5', 'Specularity', 'SWR Diffuse SOC']

        # Insert the table at the placeholder location
        table = doc.tables[3]

        # Add column labels to the first row
        header_row = table.rows[0]
        for idx, label in enumerate(column_labels):
            header_row.cells[idx].text = label

        for sample in meas_data.sample_dict:

            row = table.add_row()
            row.cells[0].text= sample

            row.cells[1].text = f"{np.around(meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['avg'], 2)}±{np.around(meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['uncertainty'], 2)} %"

            row.cells[2].text = f"{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['avg'], 1)}±{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['uncertainty'], 1)} %"

            row.cells[3].text = f"{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['mrad7mean'], 1)}±{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['uncertainty7'], 1) } %"

            row.cells[4].text = f"{np.around(np.mean(meas_data.sample_dict[sample]['dns_data'].data_dict.sigma_arr), 2)}±{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['sig_uncertainty'], 2)} mrad"

            row.cells[5].text = f"{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['avg'], 1)}±{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['uncertainty'], 1)} %"


        # If more than one sample, add an "average" row
        if len(meas_data.sample_dict) > 1:

            # Initialize accumulators for averages
            lambda_avg_acc = 0
            lambda_unc_acc = 0
            soc_avg_acc = 0
            soc_unc_acc = 0
            dns_mrad7mean_acc = 0
            dns_uncertainty7_acc = 0
            dns_sigma_acc = 0
            soc_diff_acc=0
            soc_diff_unc_acc=0
            spec_acc=0
            spec_unc_acc=0

            sample_count = len(meas_data.sample_dict)  # Number of samples

            # Iterate through samples to calculate totals
            for sample in meas_data.sample_dict:
                # Extract values for readability
                lambda_avg = meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['avg']
                lambda_unc = meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['uncertainty']

                soc_avg = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['avg']
                soc_unc = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['uncertainty']

                dns_mrad7mean = meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['mrad7mean']
                dns_uncertainty7 = meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['uncertainty7']
                dns_sigma = meas_data.sample_dict[sample]['dns_data'].data_dict.sigma

                soc_diff = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['avg']
                soc_diff_unc = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['uncertainty']

                spec_avg=np.mean(meas_data.sample_dict[sample]['dns_data'].data_dict.sigma_arr)
                spec_unc=meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['sig_uncertainty']

                # Accumulate values for averages
                lambda_avg_acc += lambda_avg
                lambda_unc_acc += lambda_unc
                soc_avg_acc += soc_avg
                soc_unc_acc += soc_unc
                dns_mrad7mean_acc += dns_mrad7mean
                dns_uncertainty7_acc += dns_uncertainty7
                dns_sigma_acc += dns_sigma
                soc_diff_unc_acc+=soc_diff_unc
                soc_diff_acc+= soc_diff
                spec_acc+=spec_avg
                spec_unc_acc+=spec_unc

            # Compute averages
            lambda_avg_mean = lambda_avg_acc / sample_count
            lambda_unc_mean = lambda_unc_acc / sample_count
            soc_avg_mean = soc_avg_acc / sample_count
            soc_unc_mean = soc_unc_acc / sample_count
            dns_mrad7mean_mean = dns_mrad7mean_acc / sample_count
            dns_uncertainty7_mean = dns_uncertainty7_acc / sample_count
            dns_sigma_mean = dns_sigma_acc / sample_count
            soc_diff_mean = soc_diff_acc/sample_count
            soc_diff_unc_mean= soc_diff_unc_acc/sample_count
            spec_mean= spec_acc/sample_count
            spec_unc_mean= spec_unc_acc/sample_count

            # Populate the table with rounded averages
            row = table.add_row()
            row.cells[0].text = "Averages"  # Label for the averages row
            row.cells[1].text = f"{np.around(lambda_avg_mean, 2)}±{np.around(lambda_unc_mean, 2)} %"
            row.cells[2].text = f"{np.around(soc_avg_mean, 1)}±{np.around(soc_unc_mean, 1)} %"
            row.cells[3].text = f"{np.around(dns_mrad7mean_mean, 1)}±{np.around(dns_uncertainty7_mean, 0)} %"
            row.cells[4].text = f"{np.around(spec_mean, 2)}±{np.around(spec_unc_mean, 2)} mrad"
            row.cells[5].text = f"{np.around(soc_diff_mean, 1)}±{np.around(soc_diff_unc_mean, 1)} %"


        for paragraph in doc.paragraphs:
            if place_holder in paragraph.text:
                paragraph.text = ""  # Clear the placeholder text
                for idx, sample in enumerate(meas_data.sample_dict):
                    
                    figure_line =paragraph.insert_paragraph_before()
                    run = figure_line.add_run()
                    run.bold=True
                    run.add_text(sample)
                    run.add_break()
                    figure_line.alignment= WD_ALIGN_PARAGRAPH.LEFT

                    handle_line_1 = paragraph.insert_paragraph_before()
                    handle_line_1.alignment= WD_ALIGN_PARAGRAPH.CENTER
                    run = handle_line_1.add_run()
                    run.add_text("[" + sample + "ref]")
                    run.add_break()

                    picture_line_1=paragraph.insert_paragraph_before()
                    run=picture_line_1.add_run()
                    picture_line_1.alignment= WD_ALIGN_PARAGRAPH.CENTER
                    run.add_text("Figure "+str(2*idx+2)+". Reflectivity data from "+sample+".")
                    run.add_break()
            
                    picture_line_2=paragraph.insert_paragraph_before()
                    run=picture_line_2.add_run()
                    picture_line_2.alignment= WD_ALIGN_PARAGRAPH.CENTER
                    run.add_text("[" + sample + "spec]")
                    run.add_break()

                    handle_line_2=paragraph.insert_paragraph_before()
                    handle_line_2.alignment= WD_ALIGN_PARAGRAPH.CENTER
                    run = handle_line_2.add_run()
                    run.add_text("Figure "+str(2*idx+3)+". Specularity data from "+sample+".")
                    run.add_break()
#___________________________________________________________________________
    def insert_formatting2(self, doc, meas_data, place_holder):
        """
        Create a table with sample data and averages, inserting it at the placeholder in the document.

        Args:
            doc: The document object where the table should be inserted.
            placeholder: The location in the document where the table should replace or be added.
            meas_data: An object containing the sample data in sample_dict.
        """
        # Define the column labels
        column_labels = ['Sample ID', 'SWR Hemi L1050', 'SWR Hemi SOC', 'Specular Ref at 7.5', 'Specularity', 'SWR Diffuse SOC']

        # Insert the table at the placeholder location
        table = doc.tables[3]

        # Add column labels to the first row
        header_row = table.rows[0]
        for idx, label in enumerate(column_labels):
            header_row.cells[idx].text = label

        for sample in meas_data.sample_dict:

            row = table.add_row()
            row.cells[0].text= sample
            if meas_data.sample_dict.get(sample, {}).get('dns_data') is not None:
                
                row.cells[3].text = f"{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['mrad7mean'], 1)}±{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['uncertainty7'], 1) } %"

                row.cells[4].text = f"{np.around(np.mean(meas_data.sample_dict[sample]['dns_data'].data_dict.sigma_arr), 2)}±{np.around(meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['sig_uncertainty'], 2)} mrad"
            
            if meas_data.sample_dict.get(sample, {}).get('soc_data') is not None:

                row.cells[2].text = f"{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['avg'], 1)}±{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['uncertainty'], 1)} %"


                row.cells[5].text = f"{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['avg'], 1)}±{np.around(meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['uncertainty'], 1)} %"
            if meas_data.sample_dict.get(sample, {}).get('lambda_data') is not None:

                row.cells[1].text = f"{np.around(meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['avg'], 2)}±{np.around(meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['uncertainty'], 2)} %"

    


        # If more than one sample, add an "average" row
        if len(meas_data.sample_dict) > 1:

            # Initialize accumulators for averages
            lambda_avg_acc = 0
            lambda_unc_acc = 0
            soc_avg_acc = 0
            soc_unc_acc = 0
            dns_mrad7mean_acc = 0
            dns_uncertainty7_acc = 0
            dns_sigma_acc = 0
            soc_diff_acc=0
            soc_diff_unc_acc=0
            spec_acc=0
            spec_unc_acc=0

            sample_count = len(meas_data.sample_dict)  # Number of samples
            L_num=0
            SOC_num=0
            dns_num=0
            # Iterate through samples to calculate totals
            for sample in meas_data.sample_dict:
                # Extract values for readability
                if meas_data.sample_dict.get(sample, {}).get('lambda_data') is not None:
                    lambda_avg = meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['avg']
                    lambda_unc = meas_data.sample_dict[sample]['lambda_data'].data_dict.summary_stats['hemispherical']['uncertainty']
                    L_num+=1
                else:
                    lambda_avg=0
                    lambda_unc=0
                if meas_data.sample_dict.get(sample, {}).get('soc_data') is not None:                
                    soc_avg = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['avg']
                    soc_unc = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['hemispherical']['uncertainty']
                    soc_diff = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['avg']
                    soc_diff_unc = meas_data.sample_dict[sample]['soc_data'].data_dict.summary_stats['diffuse']['uncertainty']
                    SOC_num+=1
                else:
                    soc_avg=0
                    soc_unc=0
                    soc_diff=0
                    soc_diff_unc=0
                if meas_data.sample_dict.get(sample, {}).get('dns_data') is not None:
                    dns_mrad7mean = meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['mrad7mean']
                    dns_uncertainty7 = meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['uncertainty7']
                    dns_sigma = meas_data.sample_dict[sample]['dns_data'].data_dict.sigma
                    spec_avg=np.mean(meas_data.sample_dict[sample]['dns_data'].data_dict.sigma_arr)
                    spec_unc=meas_data.sample_dict[sample]['dns_data'].data_dict.summary_stats['sig_uncertainty']
                    dns_num+=1
                else:
                    dns_mrad7mean=0
                    dns_uncertainty7=0
                    dns_sigma=0
                    spec_avg=0
                    spec_unc=0


                # Accumulate values for averages
                lambda_avg_acc += lambda_avg
                lambda_unc_acc += lambda_unc
                soc_avg_acc += soc_avg
                soc_unc_acc += soc_unc
                dns_mrad7mean_acc += dns_mrad7mean
                dns_uncertainty7_acc += dns_uncertainty7
                dns_sigma_acc += dns_sigma
                soc_diff_unc_acc+=soc_diff_unc
                soc_diff_acc+= soc_diff
                spec_acc+=spec_avg
                spec_unc_acc+=spec_unc
            
            if L_num>0:
                lambda_avg_mean = lambda_avg_acc / L_num
                lambda_unc_mean = lambda_unc_acc / L_num
            else:
                lambda_avg_mean=0
                lambda_unc_mean=0

            if SOC_num>0:
                soc_avg_mean = soc_avg_acc / SOC_num
                soc_unc_mean = soc_unc_acc / SOC_num
                soc_diff_mean = soc_diff_acc/ SOC_num
                soc_diff_unc_mean= soc_diff_unc_acc/ SOC_num
            else:
                soc_avg_mean=0
                soc_unc_mean=0
                soc_diff_mean=0
                soc_diff_unc_mean=0
            
            if dns_num>0:
                dns_mrad7mean_mean = dns_mrad7mean_acc / dns_num
                dns_uncertainty7_mean = dns_uncertainty7_acc / dns_num
                dns_sigma_mean = dns_sigma_acc / dns_num
                spec_mean= spec_acc/dns_num
                spec_unc_mean= spec_unc_acc/dns_num
            else:
                dns_mrad7mean_mean=0
                dns_uncertainty7_mean=0
                dns_sigma_mean=0
                spec_mean=0
                spec_unc_mean=0
            # Compute averages


            # Populate the table with rounded averages
            row = table.add_row()
            row.cells[0].text = "Averages"  # Label for the averages row
            row.cells[1].text = f"{np.around(lambda_avg_mean, 2)}±{np.around(lambda_unc_mean, 2)} %"
            row.cells[2].text = f"{np.around(soc_avg_mean, 1)}±{np.around(soc_unc_mean, 1)} %"
            row.cells[3].text = f"{np.around(dns_mrad7mean_mean, 1)}±{np.around(dns_uncertainty7_mean, 1)} %"
            row.cells[4].text = f"{np.around(spec_mean, 2)}±{np.around(spec_unc_mean, 2)} mrad"
            row.cells[5].text = f"{np.around(soc_diff_mean, 1)}±{np.around(soc_diff_unc_mean, 1)} %"

        #this needs a counter
        for paragraph in doc.paragraphs:
            if place_holder in paragraph.text:
                paragraph.text = ""  # Clear the placeholder text
                fig_count=2
                for idx, sample in enumerate(natsorted(meas_data.sample_dict)):
                    
                    figure_line =paragraph.insert_paragraph_before()
                    run = figure_line.add_run()
                    run.bold=True
                    run.add_text(sample)
                    run.add_break()
                    figure_line.alignment= WD_ALIGN_PARAGRAPH.LEFT

                    handle_line_1 = paragraph.insert_paragraph_before()
                    handle_line_1.alignment= WD_ALIGN_PARAGRAPH.CENTER
                    run = handle_line_1.add_run()
                    run.add_text("[" + sample + "ref]")
                    run.add_break()

                    picture_line_1=paragraph.insert_paragraph_before()
                    run=picture_line_1.add_run()
                    picture_line_1.alignment= WD_ALIGN_PARAGRAPH.CENTER

                    if meas_data.sample_dict.get(sample, {}).get('dns_data') is not None:
                        run.add_text("Figure "+str(fig_count)+". Reflectivity data from "+sample+".")
                        fig_count+=1
                        run.add_break()

                        picture_line_2=paragraph.insert_paragraph_before()
                        run=picture_line_2.add_run()
                        picture_line_2.alignment= WD_ALIGN_PARAGRAPH.CENTER
                        run.add_text("[" + sample + "spec]")
                        run.add_break()

                        handle_line_2=paragraph.insert_paragraph_before()
                        handle_line_2.alignment= WD_ALIGN_PARAGRAPH.CENTER
                        run = handle_line_2.add_run()
                        run.add_text("Figure "+str(fig_count)+". Specularity data from "+sample+".")
                        fig_count+=1
                        run.add_break()
                    else:
                        run.add_text("Figure "+str(fig_count)+". Reflectivity data from "+sample+".")
                        fig_count+=1
                        run.add_break()