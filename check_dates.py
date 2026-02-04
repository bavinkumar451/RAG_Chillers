import pandas as pd
import glob
import os

def check_available_dates(folder_path, month_name):
    """Check what dates are available in raw data"""
    
    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
    all_dates = set()
    
    for file_path in csv_files:
        try:
            df = pd.read_csv(file_path)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            dates = df['timestamp'].dt.date.unique()
            all_dates.update(dates)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
    
    # Sort dates
    sorted_dates = sorted(all_dates)
    
    print(f"\n{month_name} - Available dates ({len(sorted_dates)} days):")
    print("-" * 50)
    for date in sorted_dates:
        print(date)
    
    # Check for missing dates
    if sorted_dates:
        start_date = sorted_dates[0]
        end_date = sorted_dates[-1]
        date_range = pd.date_range(start=start_date, end=end_date)
        missing_dates = [d.date() for d in date_range if d.date() not in sorted_dates]
        
        if missing_dates:
            print(f"\nMissing dates in range ({len(missing_dates)} days):")
            for date in missing_dates:
                print(date)

# Check November data
nov_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data__nov"
check_available_dates(nov_folder, "NOVEMBER")

# Check October data
oct_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data_oct"
check_available_dates(oct_folder, "OCTOBER")
