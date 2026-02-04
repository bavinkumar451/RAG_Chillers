import os
import shutil
import glob

def reorganize_files(base_folder):
    """Reorganize files into chiller-wise folders"""
    
    # Get all CSV files in the base folder
    csv_files = glob.glob(os.path.join(base_folder, "*.csv"))
    
    for file_path in csv_files:
        filename = os.path.basename(file_path)
        
        # Extract chiller name from filename (e.g., "SAT1_CHL_02_2025-11-15_15min.csv")
        parts = filename.split("_")
        if len(parts) >= 4:
            # Chiller name is first 3 parts: SAT1_CHL_02
            chiller_name = "_".join(parts[:3])  # Gets "SAT1_CHL_02"
            date_part = parts[3]                 # Gets "2025-11-15"
            
            # Create chiller folder
            chiller_folder = os.path.join(base_folder, chiller_name)
            if not os.path.exists(chiller_folder):
                os.makedirs(chiller_folder)
                print(f"Created folder: {chiller_name}")
            
            # New filename (just date and suffix)
            new_filename = f"{date_part}_15min.csv"
            new_path = os.path.join(chiller_folder, new_filename)
            
            # Move the file
            shutil.move(file_path, new_path)
            print(f"Moved: {filename} -> {chiller_name}/{new_filename}")

def main():
    base_path = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min"
    
    # Reorganize November files
    nov_folder = os.path.join(base_path, "November")
    if os.path.exists(nov_folder):
        print("Reorganizing November files...")
        reorganize_files(nov_folder)
    
    # Reorganize October files
    oct_folder = os.path.join(base_path, "October")
    if os.path.exists(oct_folder):
        print("\nReorganizing October files...")
        reorganize_files(oct_folder)
    
    print("\nReorganization complete!")

if __name__ == "__main__":
    main()