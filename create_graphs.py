import pandas as pd
import matplotlib.pyplot as plt
import os
import glob

def create_daily_graphs(base_folder, output_base):
    """Create graphs for each chiller's daily data"""
    
    # Get all chiller folders
    chiller_folders = [f for f in os.listdir(base_folder) if os.path.isdir(os.path.join(base_folder, f))]
    
    for chiller in sorted(chiller_folders):
        chiller_path = os.path.join(base_folder, chiller)
        csv_files = glob.glob(os.path.join(chiller_path, "*.csv"))
        
        # Create output folder for this chiller
        output_folder = os.path.join(output_base, chiller)
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        
        print(f"\nProcessing {chiller}...")
        
        for csv_file in sorted(csv_files):
            filename = os.path.basename(csv_file)
            date_str = filename.replace('_15min.csv', '')
            
            try:
                df = pd.read_csv(csv_file)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                
                # Get unique tags
                tags = df['tag_name'].unique()
                
                # Create figure with subplots for each tag
                n_tags = len(tags)
                fig, axes = plt.subplots(n_tags, 1, figsize=(15, 4*n_tags))
                if n_tags == 1:
                    axes = [axes]
                
                fig.suptitle(f'{chiller} - {date_str}', fontsize=16, fontweight='bold')
                
                for idx, tag in enumerate(sorted(tags)):
                    tag_data = df[df['tag_name'] == tag]
                    
                    axes[idx].plot(tag_data['timestamp'], tag_data['tag_value'], 
                                  marker='o', markersize=3, linewidth=1.5)
                    axes[idx].set_title(tag, fontsize=12, fontweight='bold')
                    axes[idx].set_xlabel('Time')
                    axes[idx].set_ylabel('Value')
                    axes[idx].grid(True, alpha=0.3)
                    axes[idx].tick_params(axis='x', rotation=45)
                
                plt.tight_layout()
                
                # Save graph
                output_file = os.path.join(output_folder, f"{date_str}_graph.png")
                plt.savefig(output_file, dpi=100, bbox_inches='tight')
                plt.close()
                
                print(f"  Created: {date_str}_graph.png")
                
            except Exception as e:
                print(f"  Error processing {filename}: {e}")

def main():
    # Process November
    nov_folder = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min\November"
    nov_output = r"c:\Users\bavin\Desktop\Chiller Project\Graphs\November"
    
    print("Creating graphs for November data...")
    create_daily_graphs(nov_folder, nov_output)
    
    # Process October
    oct_folder = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min\October"
    oct_output = r"c:\Users\bavin\Desktop\Chiller Project\Graphs\October"
    
    print("\n\nCreating graphs for October data...")
    create_daily_graphs(oct_folder, oct_output)
    
    print("\n\nAll graphs created successfully!")

if __name__ == "__main__":
    main()
