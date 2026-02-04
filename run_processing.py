"""
Simple script to process chiller data
Run this to separate chiller data by day and reduce to 15-minute intervals
"""

import subprocess
import sys
import os

def run_processing():
    """Run the chiller data processing"""
    
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path to the enhanced processing script
    processing_script = os.path.join(script_dir, "process_chiller_data_enhanced.py")
    
    print("Starting chiller data processing...")
    print("This will:")
    print("1. Read all CSV files from raw_data__nov and raw_data_oct folders")
    print("2. Separate data by chiller (asset_code) and day")
    print("3. Reduce data frequency from every second to every 15 minutes")
    print("4. Save processed files in Processed_Data_15min folder")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    
    try:
        input()
    except KeyboardInterrupt:
        print("\nProcessing cancelled.")
        return
    
    try:
        # Run the processing script
        result = subprocess.run([sys.executable, processing_script], 
                              capture_output=False, 
                              text=True)
        
        if result.returncode == 0:
            print("\n✅ Processing completed successfully!")
        else:
            print(f"\n❌ Processing failed with return code: {result.returncode}")
            
    except Exception as e:
        print(f"\n❌ Error running processing script: {str(e)}")

if __name__ == "__main__":
    run_processing()