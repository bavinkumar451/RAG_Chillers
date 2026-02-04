import pandas as pd
import glob
import os
from datetime import datetime, timedelta

def analyze_missing_dates(folder_path, month_name, start_date, end_date):
    """Analyze missing dates for each chiller"""
    
    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
    chiller_dates = {}
    
    # Collect dates for each chiller
    for file_path in csv_files:
        try:
            df = pd.read_csv(file_path)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            
            for chiller in df['asset_code'].unique():
                if chiller not in chiller_dates:
                    chiller_dates[chiller] = set()
                
                chiller_data = df[df['asset_code'] == chiller]
                dates = chiller_data['date'].unique()
                chiller_dates[chiller].update(dates)
        except Exception as e:
            print(f"Error: {e}")
    
    # Generate expected date range
    expected_dates = []
    current = start_date
    while current <= end_date:
        expected_dates.append(current)
        current += timedelta(days=1)
    
    print(f"\n{'='*70}")
    print(f"{month_name} DATA ANALYSIS")
    print(f"Expected: {len(expected_dates)} days ({start_date} to {end_date})")
    print(f"{'='*70}\n")
    
    for chiller in sorted(chiller_dates.keys()):
        actual_dates = sorted(chiller_dates[chiller])
        missing_dates = [d for d in expected_dates if d not in actual_dates]
        
        print(f"{chiller}:")
        print(f"  Has: {len(actual_dates)} days")
        print(f"  Missing: {len(missing_dates)} days")
        
        if missing_dates:
            print(f"  Missing dates:")
            for date in missing_dates:
                print(f"    - {date}")
        print()

# November analysis (Nov 1-30, 2025)
nov_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data__nov"
nov_start = datetime(2025, 11, 1).date()
nov_end = datetime(2025, 11, 30).date()
analyze_missing_dates(nov_folder, "NOVEMBER", nov_start, nov_end)

# October analysis (Oct 1-31, 2025)
oct_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data_oct"
oct_start = datetime(2025, 10, 1).date()
oct_end = datetime(2025, 10, 31).date()
analyze_missing_dates(oct_folder, "OCTOBER", oct_start, oct_end)
