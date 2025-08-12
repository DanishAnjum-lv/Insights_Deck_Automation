import os
from comtypes.client import CreateObject
# base_path = "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\"

# List of folders containing PowerPoint files
folders = [
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide2",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide5",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide6",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide7",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide8",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide12",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide16",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide19",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide20",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide21",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide22",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide23",
    "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\Output_PPTs\\Slide24"
    
]

# Path to save the combined presentation
output_path = "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation version 2\\Insights_Deck_Automation\\final_combined.pptx"

ppt_app = CreateObject("PowerPoint.Application")
ppt_app.Visible = True  # Set to False if you don't want the PowerPoint GUI to show

final_presentation = ppt_app.Presentations.Add()

for folder in folders:
    if not os.path.exists(folder):
        print(f"Folder not found: {folder}")
        continue

    for file_name in os.listdir(folder):
        file_path = os.path.join(folder, file_name)
        if file_name.endswith(".pptx"):
            print(f"Processing file: {file_path}")
            if not os.path.exists(file_path):
                print(f"File not found: {file_path}")
                continue

            try:
                current_presentation = ppt_app.Presentations.Open(file_path)
                for slide in current_presentation.Slides:
                    slide.Copy()
                    final_presentation.Slides.Paste()
                current_presentation.Close()
            except Exception as e:
                print(f"Error processing {file_path}: {e}")

final_presentation.SaveAs(output_path)
final_presentation.Close()
ppt_app.Quit()