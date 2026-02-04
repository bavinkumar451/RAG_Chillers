import pandas as pd
import os
from datetime import datetime
import glob

def process_chiller_data(input_folder, output_folder):
    """
    Process chiller data files to separate by chiller and day, 
    and reduce data frequency to 15-minute intervals
    """
    
    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Get all CSV files in the input folder
    csv_files = glob.glob(os.path.join(input_folder, "*.csv"))
    
    for file_path in csv_files:
        print(f"Processing: {os.path.basename(file_path)}")
        
        try:
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Extract date from timestamp
            df['date'] = df['timestamp'].dt.date
            
            # Get unique chillers and dates
            unique_chillers = df['asset_code'].unique()
            unique_dates = df['date'].unique()
            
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
                    # Group by tag_name and resample each group
                    resampled_data = []
                    
                    for tag_name in chiller_date_data['tag_name'].unique():
                        tag_data = chiller_date_data[chiller_date_data['tag_name'] == tag_name]
                        
                        # Resample to 15-minute intervals, taking the mean of tag_value
                        resampled_tag = tag_data.resample('15min').agg({
                            'asset_code': 'first',
                            'tag_name': 'first',
                            'tag_value': 'mean',
                            'threshold_status': 'first',
                            'date': 'first'
                        })
                        
                        # Only keep rows where we have actual data
                        resampled_tag = resampled_tag[resampled_tag['asset_code'].notna()]
                        
                        if not resampled_tag.empty:
                            resampled_data.append(resampled_tag)
                    
                    if resampled_data:
                        # Combine all tag data for this chiller and date
                        combined_data = pd.concat(resampled_data)
                        
                        # Reset index to get timestamp back as column
                        combined_data.reset_index(inplace=True)
                        
                        # Remove the date column as it's redundant
                        combined_data.drop('date', axis=1, inplace=True)
                        
                        # Create chiller folder
                        chiller_folder = os.path.join(output_folder, chiller)
                        if not os.path.exists(chiller_folder):
                            os.makedirs(chiller_folder)
                        
                        # Create output filename with just the date
                        date_str = date.strftime('%Y-%m-%d')
                        output_filename = f"{date_str}_15min.csv"
                        output_path = os.path.join(chiller_folder, output_filename)
                        
                        # Save to CSV
                        combined_data.to_csv(output_path, index=False)
                        print(f"  Created: {output_filename} ({len(combined_data)} records)")
        
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")

def main():
    # Define input and output folders
    input_folder_nov = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data__nov"
    input_folder_oct = r"c:\Users\bavin\Desktop\Chiller Project\Chiller_raw_data\raw_data_oct"
    output_folder = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min"
    
    print("Processing November data...")
    process_chiller_data(input_folder_nov, os.path.join(output_folder, "November"))
    
    print("\nProcessing October data...")
    process_chiller_data(input_folder_oct, os.path.join(output_folder, "October"))
    
    print("\nProcessing complete!")

if __name__ == "__main__":
    main()