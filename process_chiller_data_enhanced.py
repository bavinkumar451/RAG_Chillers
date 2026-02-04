import pandas as pd
import os
from datetime import datetime
import glob
import numpy as np

def process_chiller_data_enhanced(input_folder, output_folder):
    """
    Enhanced version: Process chiller data files to separate by chiller and day, 
    and reduce data frequency to 15-minute intervals with better handling
    """
    
    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Get all CSV files in the input folder
    csv_files = glob.glob(os.path.join(input_folder, "*.csv"))
    
    summary_stats = {
        'total_files_processed': 0,
        'total_output_files': 0,
        'chillers_found': set(),
        'date_range': {'start': None, 'end': None},
        'errors': []
    }
    
    for file_path in csv_files:
        print(f"Processing: {os.path.basename(file_path)}")
        summary_stats['total_files_processed'] += 1
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Validate required columns
            required_columns = ['asset_code', 'tag_name', 'tag_value', 'timestamp', 'threshold_status']
            if not all(col in df.columns for col in required_columns):
                raise ValueError(f"Missing required columns. Expected: {required_columns}")
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            
            # Remove rows with invalid timestamps
            df = df.dropna(subset=['timestamp'])
            
            if df.empty:
                print(f"  Warning: No valid data found in {os.path.basename(file_path)}")
                continue
            
            # Extract date from timestamp
            df['date'] = df['timestamp'].dt.date
            
            # Update summary stats
            summary_stats['chillers_found'].update(df['asset_code'].unique())
            
            min_date = df['timestamp'].min().date()
            max_date = df['timestamp'].max().date()
            
            if summary_stats['date_range']['start'] is None or min_date < summary_stats['date_range']['start']:
                summary_stats['date_range']['start'] = min_date
            if summary_stats['date_range']['end'] is None or max_date > summary_stats['date_range']['end']:
                summary_stats['date_range']['end'] = max_date
            
            # Get unique chillers and dates
            unique_chillers = df['asset_code'].unique()
            unique_dates = df['date'].unique()
            
            print(f"  Found {len(unique_chillers)} chillers and {len(unique_dates)} dates")
            
            # Process each chiller for each date
            for chiller in unique_chillers:
                for date in unique_dates:
                    # Filter data for specific chiller and date
                    chiller_date_data = df[
                        (df['asset_code'] == chiller) & 
                        (df['date'] == date)
                    ].copy()
                    
                    if chiller_date_data.empty:
                        continue
                    
                    # Sort by timestamp
                    chiller_date_data = chiller_date_data.sort_values('timestamp')
                    
                    # Set timestamp as index for resampling
                    chiller_date_data.set_index('timestamp', inplace=True)
                    
                    # Resample to 15-minute intervals
                    resampled_data = []
                    
                    for tag_name in chiller_date_data['tag_name'].unique():
                        tag_data = chiller_date_data[chiller_date_data['tag_name'] == tag_name]
                        
                        # Resample to 15-minute intervals
                        resampled_tag = tag_data.resample('15T').agg({
                            'asset_code': 'first',
                            'tag_name': 'first',
                            'tag_value': 'mean',  # Average for numerical values
                            'threshold_status': lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else x.iloc[0],  # Most common value
                            'date': 'first'
                        })
                        
                        # Remove rows where all values are NaN (no data in that 15-min window)
                        resampled_tag = resampled_tag.dropna(subset=['tag_value'])
                        
                        if not resampled_tag.empty:
                            resampled_data.append(resampled_tag)
                    
                    if resampled_data:
                        # Combine all tag data for this chiller and date
                        combined_data = pd.concat(resampled_data)
                        
                        # Reset index to get timestamp back as column
                        combined_data.reset_index(inplace=True)
                        
                        # Remove the date column as it's redundant
                        combined_data.drop('date', axis=1, inplace=True)
                        
                        # Round numerical values to reasonable precision
                        combined_data['tag_value'] = combined_data['tag_value'].round(4)
                        
                        # Create output filename
                        date_str = date.strftime('%Y-%m-%d')
                        output_filename = f"{chiller}_{date_str}_15min.csv"
                        output_path = os.path.join(output_folder, output_filename)
                        
                        # Save to CSV
                        combined_data.to_csv(output_path, index=False)
                        summary_stats['total_output_files'] += 1
                        
                        print(f"    Created: {output_filename} ({len(combined_data)} records)")
        
        except Exception as e:
            error_msg = f"Error processing {os.path.basename(file_path)}: {str(e)}"
            print(f"  {error_msg}")
            summary_stats['errors'].append(error_msg)
    
    return summary_stats

def print_summary(summary_stats):
    """Print processing summary"""
    print("\n" + "="*60)
    print("PROCESSING SUMMARY")
    print("="*60)
    print(f"Total input files processed: {summary_stats['total_files_processed']}")
    print(f"Total output files created: {summary_stats['total_output_files']}")
    print(f"Number of unique chillers: {len(summary_stats['chillers_found'])}")
    print(f"Chillers found: {', '.join(sorted(summary_stats['chillers_found']))}")
    
    if summary_stats['date_range']['start'] and summary_stats['date_range']['end']:
        print(f"Date range: {summary_stats['date_range']['start']} to {summary_stats['date_range']['end']}")
    
    if summary_stats['errors']:
        print(f"\nErrors encountered: {len(summary_stats['errors'])}")
        for error in summary_stats['errors']:
            print(f"  - {error}")
    else:
        print("\nNo errors encountered!")
    
    print("="*60)

def main():
    # Define input and output folders
    input_folder_nov = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data__nov"
    input_folder_oct = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data_oct"
    output_folder = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min"
    
    print("Starting chiller data processing...")
    print("This will separate data by chiller and day, and reduce frequency to 15-minute intervals\n")
    
    # Process November data
    print("Processing November data...")
    nov_output = os.path.join(output_folder, "November")
    nov_stats = process_chiller_data_enhanced(input_folder_nov, nov_output)
    
    # Process October data
    print("\nProcessing October data...")
    oct_output = os.path.join(output_folder, "October")
    oct_stats = process_chiller_data_enhanced(input_folder_oct, oct_output)
    
    # Combine statistics
    combined_stats = {
        'total_files_processed': nov_stats['total_files_processed'] + oct_stats['total_files_processed'],
        'total_output_files': nov_stats['total_output_files'] + oct_stats['total_output_files'],
        'chillers_found': nov_stats['chillers_found'].union(oct_stats['chillers_found']),
        'date_range': {
            'start': min(filter(None, [nov_stats['date_range']['start'], oct_stats['date_range']['start']])),
            'end': max(filter(None, [nov_stats['date_range']['end'], oct_stats['date_range']['end']]))
        },
        'errors': nov_stats['errors'] + oct_stats['errors']
    }
    
    print_summary(combined_stats)
    
    print(f"\nProcessed files are saved in:")
    print(f"  November: {nov_output}")
    print(f"  October: {oct_output}")

if __name__ == "__main__":
    main()