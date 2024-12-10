# This is the readme file for Insights Deck Automation. 

### Code Written by Aisvath R - Please reach out in case of any clarifications

All of the codes available in here will be responsible for reading the sellout file, Getting it into an excel format that is needed for each chart and table in each slide for the Insights deck, then converting it into Json if needed and finally putting it into the template & getting the output ppt. 


The Folder struvture has been defined here for your reference 

1. main.py : Contains the main function that will call the rest of the functions for executing the automation end to end. (this bit will be written after the rest of the code has been lined up)

2. Automation : this folder holds indivdual functions needed to fill the necessary data into the necessary slide number in the template. (The functions for each slide will be a separate py file) - ex: slide 1. py will be the main function for automating slide 1

3. Non-thinkcell Automation : this folder holds indivdual functions needed to fill the necessary data into the necessary slide number in the template. This is specifically for non thinkcell charts in each slide like tables 

4. PPT Templates : Holds the PPT template that we will be working with for every iteration that contains the Insights deck. 

5. PPTC_files : Should hold a folder for each slide wherein their respective PPTC (JSON format) data points are located. 

6. Json_formats : Each data chart for thinkcell needs it's own excel format which will be available in here.

7. Excel_templates : Folder where there will be slide wise demarcation to hold each Excel sheet required for each slide. 

8. Excel_Automation : Folder that houses the code to identify the Sellout file, aggregate it at each layer needed to fill the slide & generate excel sheets for each cut of the data that will be populated into the slides. 

9. Sellout_files : This folder holds the sellout files needed for the Insights deck and the processes associated with it. 




