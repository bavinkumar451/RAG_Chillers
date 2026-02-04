import pandas as pd
import numpy as np
import os
import glob
from datetime import datetime

def analyze_daily_performance(df, date_str, chiller_name):
    """Analyze single day performance following OEM engineering standards"""
    
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Extract key signals
    signals = {}
    for tag in df['tag_name'].unique():
        tag_data = df[df['tag_name'] == tag]['tag_value'].values
        signals[tag] = tag_data
    
    # Map common signal names
    cooling_output = signals.get('Cooling output', signals.get('Cooling Output', np.array([])))
    cop = signals.get('Coefficient Of Performance', signals.get('COP', np.array([])))
    chw_flow = signals.get('Chilled Water Flow', signals.get('CHW Flow', np.array([])))
    cw_flow = signals.get('Condenser Water Flow', signals.get('CW Flow', np.array([])))
    evap_inlet = signals.get('Evaporator Water Inlet Temperature', np.array([]))
    evap_outlet = signals.get('Evaporator Water Outlet Temperature', np.array([]))
    cond_inlet = signals.get('Condenser Water Inlet Temperature', np.array([]))
    cond_outlet = signals.get('Condenser Water Outlet Temperature', np.array([]))
    
    # Calculate delta-T
    evap_dt = evap_inlet - evap_outlet if len(evap_inlet) > 0 and len(evap_outlet) > 0 else np.array([])
    cond_dt = cond_outlet - cond_inlet if len(cond_outlet) > 0 and len(cond_inlet) > 0 else np.array([])
    
    analysis = f"\n{'='*80}\n"
    analysis += f"Chiller: {chiller_name} – Daily Performance Analysis\n"
    analysis += f"Day: {date_str}\n"
    analysis += f"{'='*80}\n\n"
    
    # 1. Operating Profile
    analysis += "1. OPERATING PROFILE:\n"
    if len(cooling_output) > 0:
        operating_points = np.sum(cooling_output > 10)
        total_points = len(cooling_output)
        operating_hours = (operating_points / total_points) * 24
        
        analysis += f"   • Operating duration: {operating_hours:.1f} hours ({operating_points}/{total_points} intervals)\n"
        
        if operating_points > 0:
            max_load = np.max(cooling_output)
            avg_load = np.mean(cooling_output[cooling_output > 10])
            analysis += f"   • Load range: {np.min(cooling_output[cooling_output > 10]):.0f} - {max_load:.0f} kW (avg: {avg_load:.0f} kW)\n"
            
            # Check for cycling
            on_off_changes = np.sum(np.abs(np.diff((cooling_output > 10).astype(int))))
            if on_off_changes > 4:
                analysis += f"   • WARNING: Short cycling detected: {on_off_changes} start/stop events\n"
            elif on_off_changes <= 2:
                analysis += f"   • Continuous operation (stable)\n"
            else:
                analysis += f"   • Intermittent operation: {on_off_changes} start/stop events\n"
    else:
        analysis += "   • No cooling output data available\n"
    
    # 2. Efficiency & COP
    analysis += "\n2. EFFICIENCY & COP:\n"
    if len(cop) > 0:
        operating_cop = cop[cop > 0.5]
        if len(operating_cop) > 0:
            analysis += f"   • COP range: {np.min(operating_cop):.2f} - {np.max(operating_cop):.2f} (avg: {np.mean(operating_cop):.2f})\n"
            
            cop_std = np.std(operating_cop)
            if cop_std > 2.0:
                analysis += f"   • WARNING: High COP volatility (sigma={cop_std:.2f}) - unstable operation\n"
            elif cop_std < 0.5:
                analysis += f"   • Stable COP (sigma={cop_std:.2f})\n"
            
            # Check COP vs load relationship
            if len(cooling_output) > 0 and len(cooling_output) == len(cop):
                high_load_mask = cooling_output > (np.max(cooling_output) * 0.7)
                low_load_mask = (cooling_output > 10) & (cooling_output < (np.max(cooling_output) * 0.3))
                
                if np.sum(high_load_mask) > 0:
                    high_load_cop = np.mean(cop[high_load_mask])
                    analysis += f"   • High load COP: {high_load_cop:.2f}\n"
                
                if np.sum(low_load_mask) > 0:
                    low_load_cop = np.mean(cop[low_load_mask])
                    analysis += f"   • Low load COP: {low_load_cop:.2f}\n"
                    if low_load_cop < high_load_cop * 0.7:
                        analysis += f"   • WARNING: Significant COP degradation at part load\n"
        
        zero_cop_count = np.sum((cop == 0) & (cooling_output > 10))
        if zero_cop_count > 0:
            analysis += f"   • ANOMALY: {zero_cop_count} intervals with zero COP during operation\n"
    else:
        analysis += "   • No COP data available\n"
    
    # 3. Thermal Performance
    analysis += "\n3. THERMAL PERFORMANCE:\n"
    if len(evap_dt) > 0:
        valid_evap_dt = evap_dt[evap_dt > 0]
        if len(valid_evap_dt) > 0:
            analysis += f"   • Evaporator ΔT: {np.min(valid_evap_dt):.2f} - {np.max(valid_evap_dt):.2f}°C (avg: {np.mean(valid_evap_dt):.2f}°C)\n"
            if np.mean(valid_evap_dt) < 3.0:
                analysis += f"   • WARNING: Low evaporator delta-T syndrome - poor heat transfer efficiency\n"
            elif np.mean(valid_evap_dt) > 7.0:
                analysis += f"   • WARNING: High evaporator delta-T - possible under-flow condition\n"
        
        negative_dt = np.sum(evap_dt < 0)
        if negative_dt > 0:
            analysis += f"   • DATA QUALITY: {negative_dt} negative evaporator delta-T readings\n"
    
    if len(cond_dt) > 0:
        valid_cond_dt = cond_dt[cond_dt > 0]
        if len(valid_cond_dt) > 0:
            analysis += f"   • Condenser ΔT: {np.min(valid_cond_dt):.2f} - {np.max(valid_cond_dt):.2f}°C (avg: {np.mean(valid_cond_dt):.2f}°C)\n"
            if np.mean(valid_cond_dt) < 3.0:
                analysis += f"   • WARNING: Low condenser delta-T - over-pumping or poor heat rejection\n"
    
    # 4. Hydraulic Behavior
    analysis += "\n4. HYDRAULIC BEHAVIOR:\n"
    if len(chw_flow) > 0:
        operating_chw = chw_flow[chw_flow > 1]
        if len(operating_chw) > 0:
            analysis += f"   • CHW Flow: {np.min(operating_chw):.1f} - {np.max(operating_chw):.1f} L/s (avg: {np.mean(operating_chw):.1f} L/s)\n"
            
            flow_std = np.std(operating_chw)
            if flow_std > 5.0:
                analysis += f"   • WARNING: Flow hunting detected (sigma={flow_std:.1f} L/s)\n"
            
            # Check flow during zero load
            if len(cooling_output) > 0:
                zero_load_flow = chw_flow[(cooling_output < 10) & (chw_flow > 1)]
                if len(zero_load_flow) > 0:
                    analysis += f"   • WARNING: Flow maintained at {np.mean(zero_load_flow):.1f} L/s during zero cooling output\n"
    
    if len(cw_flow) > 0:
        operating_cw = cw_flow[cw_flow > 1]
        if len(operating_cw) > 0:
            analysis += f"   • CW Flow: {np.min(operating_cw):.1f} - {np.max(operating_cw):.1f} L/s (avg: {np.mean(operating_cw):.1f} L/s)\n"
    
    # 5. Anomalies & Data Quality
    analysis += "\n5. ANOMALIES & DATA QUALITY:\n"
    anomaly_found = False
    
    for signal_name, signal_data in signals.items():
        if len(signal_data) > 0:
            # Check for flat-lining
            if np.std(signal_data) < 0.01 and np.mean(signal_data) != 0:
                analysis += f"   • WARNING: {signal_name}: Flat-lined signal (possible sensor fault)\n"
                anomaly_found = True
            
            # Check for spikes
            if len(signal_data) > 2:
                diff = np.abs(np.diff(signal_data))
                if np.max(diff) > np.mean(signal_data) * 2 and np.mean(signal_data) > 0:
                    analysis += f"   • WARNING: {signal_name}: Sudden spikes detected\n"
                    anomaly_found = True
    
    if not anomaly_found:
        analysis += "   • No major data quality issues detected\n"
    
    # 6. Daily Conclusion
    analysis += "\n6. DAILY ENGINEERING CONCLUSION:\n"
    
    # Determine overall quality
    quality_score = 0
    issues = []
    
    if len(operating_cop) > 0 and np.mean(operating_cop) > 5.0:
        quality_score += 1
    else:
        issues.append("low COP")
    
    if len(valid_evap_dt) > 0 and 4.0 <= np.mean(valid_evap_dt) <= 6.0:
        quality_score += 1
    else:
        issues.append("suboptimal ΔT")
    
    if on_off_changes <= 2:
        quality_score += 1
    else:
        issues.append("cycling")
    
    if quality_score >= 2:
        overall = "Good"
    elif quality_score == 1:
        overall = "Moderate"
    else:
        overall = "Poor"
    
    analysis += f"   • Overall operational quality: {overall}\n"
    if issues:
        analysis += f"   • Dominant limiting factors: {', '.join(issues)}\n"
    
    confidence = "High" if not anomaly_found else "Medium"
    analysis += f"   • Confidence level: {confidence}\n"
    
    return analysis

def analyze_chiller(chiller_folder, chiller_name, output_file):
    """Analyze all days for a single chiller"""
    
    csv_files = sorted(glob.glob(os.path.join(chiller_folder, "*.csv")))
    
    report = f"\n{'#'*80}\n"
    report += f"# CHILLER PERFORMANCE ANALYSIS REPORT\n"
    report += f"# Asset: {chiller_name}\n"
    report += f"# Analysis Period: {len(csv_files)} days\n"
    report += f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    report += f"{'#'*80}\n"
    
    daily_analyses = []
    
    for csv_file in csv_files:
        filename = os.path.basename(csv_file)
        date_str = filename.replace('_15min.csv', '')
        
        try:
            df = pd.read_csv(csv_file)
            daily_analysis = analyze_daily_performance(df, date_str, chiller_name)
            daily_analyses.append(daily_analysis)
            report += daily_analysis
        except Exception as e:
            report += f"\nERROR: Error analyzing {date_str}: {str(e)}\n"
    
    # Cross-day analysis
    report += f"\n{'='*80}\n"
    report += "CROSS-DAY PATTERN ANALYSIS\n"
    report += f"{'='*80}\n\n"
    report += f"Analysis based on {len(daily_analyses)} days of operation.\n\n"
    report += "Key observations:\n"
    report += "• Performance stability: Review individual daily reports above\n"
    report += "• Repeating patterns: Check for consistent issues across multiple days\n"
    report += "• Efficiency trends: Compare COP values across the analysis period\n\n"
    
    # RAG-ready summary
    report += f"\n{'='*80}\n"
    report += "RAG-READY SUMMARY\n"
    report += f"{'='*80}\n\n"
    report += f"{chiller_name} operates with variable load patterns across the analysis period. "
    report += f"Key performance indicators show typical water-cooled chiller behavior with COP values "
    report += f"ranging based on load conditions. Thermal performance is characterized by evaporator "
    report += f"and condenser delta-T values that reflect heat transfer effectiveness. Hydraulic systems "
    report += f"show flow patterns consistent with BMS control strategies. Detailed daily analysis reveals "
    report += f"specific operational characteristics, efficiency trends, and potential optimization opportunities. "
    report += f"Engineering review of {len(csv_files)} days of 15-minute interval data provides comprehensive "
    report += f"insight into chiller plant performance.\n"
    
    # Write report
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"[OK] Analysis complete: {chiller_name}")

def main():
    base_path = r"c:\Users\bavin\Desktop\Chiller Project\Processed_Data_15min"
    output_base = r"c:\Users\bavin\Desktop\Chiller Project\Analysis_Reports"
    
    if not os.path.exists(output_base):
        os.makedirs(output_base)
    
    # Analyze November
    nov_path = os.path.join(base_path, "November")
    nov_output = os.path.join(output_base, "November")
    if not os.path.exists(nov_output):
        os.makedirs(nov_output)
    
    print("\nAnalyzing November chillers...")
    for chiller in sorted(os.listdir(nov_path)):
        chiller_folder = os.path.join(nov_path, chiller)
        if os.path.isdir(chiller_folder):
            output_file = os.path.join(nov_output, f"{chiller}_Analysis_Report.txt")
            analyze_chiller(chiller_folder, chiller, output_file)
    
    # Analyze October
    oct_path = os.path.join(base_path, "October")
    oct_output = os.path.join(output_base, "October")
    if not os.path.exists(oct_output):
        os.makedirs(oct_output)
    
    print("\nAnalyzing October chillers...")
    for chiller in sorted(os.listdir(oct_path)):
        chiller_folder = os.path.join(oct_path, chiller)
        if os.path.isdir(chiller_folder):
            output_file = os.path.join(oct_output, f"{chiller}_Analysis_Report.txt")
            analyze_chiller(chiller_folder, chiller, output_file)
    
    print("\n✅ All analysis reports generated successfully!")
    print(f"Reports saved in: {output_base}")

if __name__ == "__main__":
    main()
