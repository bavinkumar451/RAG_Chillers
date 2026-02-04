from docx import Document
import glob
import os

print("Combining all chiller reports into master database...")

master = Document()
master.add_heading('SYDNEY AIRPORT CHILLERS - MASTER ENGINEERING DATABASE', 0)
master.add_paragraph('Combined analysis of all 8 water-cooled chillers')
master.add_paragraph('')

files = sorted(glob.glob(r'Report\*.docx'))
files = [f for f in files if 'MASTER' not in f]

print(f"Found {len(files)} reports to combine\n")

for file_path in files:
    filename = os.path.basename(file_path)
    print(f"Adding: {filename}")
    
    # Add chiller name as heading
    master.add_page_break()
    master.add_heading(filename.replace('.docx', ''), 1)
    
    # Read and add all content
    doc = Document(file_path)
    for para in doc.paragraphs:
        if para.text.strip():
            master.add_paragraph(para.text)

master.save('Report/MASTER_CHILLER_DATABASE.docx')
print("\n[OK] Master database created successfully!")
print("  File: Report/MASTER_CHILLER_DATABASE.docx")
