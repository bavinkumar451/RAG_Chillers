import os
import shutil

# Delete old processed data
processed_path = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min"
if os.path.exists(processed_path):
    print("Deleting old processed data...")
    shutil.rmtree(processed_path)
    print("Done!")

print("\nNow run: python process_chiller_data.py")
print("This will reprocess with all 8+ tags included")
