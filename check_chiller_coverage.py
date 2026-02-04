import pandas as pd
import glob
import os

def check_chiller_dates(folder_path, month_name):
    """Check what dates each chiller has"""
    
    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
    chiller_dates = {}
    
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
    
    print(f"\n{month_name} - Chiller Data Summary:")
    print("=" * 60)
    for chiller in sorted(chiller_dates.keys()):
        dates = sorted(chiller_dates[chiller])
        print(f"{chiller}: {len(dates)} days")
        print(f"  Range: {dates[0]} to {dates[-1]}")

# Check November
nov_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data__nov"
check_chiller_dates(nov_folder, "NOVEMBER")

# Check October
oct_folder = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data_oct"
check_chiller_dates(oct_folder, "OCTOBER")
