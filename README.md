# RAG Chillers - Chiller Performance Analysis System

A comprehensive data analysis and RAG (Retrieval-Augmented Generation) system for monitoring and analyzing chiller performance at Sydney Airport.

## Project Overview

This project provides automated analysis of chiller performance data, generating insights, reports, and visualizations for multiple chiller units (SAT1_CHL_02 through SAT1_CHL_1B) at Sydney Airport.

## Features

- **Data Processing**: Automated processing of raw chiller data into 15-minute intervals
- **Performance Analysis**: Comprehensive analysis of chiller efficiency and operational metrics
- **RAG System**: Intelligent question-answering system for chiller data queries
- **Report Generation**: Automated generation of detailed analysis reports
- **Visualization**: Graph generation for performance trends and anomaly detection
- **Missing Data Analysis**: Detection and reporting of data gaps

## Project Structure

```
├── Analysis_Reports/          # Generated analysis reports
├── Chiller_raw_data/         # Raw chiller data files
├── Codes/                    # Jupyter notebooks and analysis code
├── Graphs/                   # Generated performance graphs
├── Processed_Data_15min/     # Processed 15-minute interval data
├── Report/                   # Comprehensive chiller reports
├── *.py                      # Python analysis scripts
└── *.txt                     # System summaries and documentation
```

## Key Components

### Data Processing Scripts
- `process_chiller_data.py` - Main data processing pipeline
- `process_chiller_data_enhanced.py` - Enhanced processing with additional features
- `clean_and_reprocess.py` - Data cleaning and reprocessing utilities

### Analysis Scripts
- `generate_analysis_reports.py` - Automated report generation
- `find_best_chiller.py` - Performance comparison and optimization
- `analyze_missing_dates.py` - Data gap analysis
- `check_chiller_coverage.py` - Coverage verification

### RAG System
- `chiller_rag_system.py` - Main RAG implementation
- `master_rag.py` - Master RAG system
- `simple_rag_system.py` - Simplified RAG interface
- `test_rag.py` - RAG system testing

### Visualization
- `create_graphs.py` - Performance graph generation
- `reorganize_files.py` - File organization utilities

## Installation

1. Clone the repository:
```bash
git clone https://github.com/bavinkumar451/RAG_Chillers.git
cd RAG_Chillers
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Data Processing
```bash
python process_chiller_data.py
```

### Generate Reports
```bash
python generate_analysis_reports.py
```

### Run RAG System
```bash
python chiller_rag_system.py
```

### Create Visualizations
```bash
python create_graphs.py
```

## Chiller Units Monitored

- SAT1_CHL_02
- SAT1_CHL_03
- SAT1_CHL_04
- SAT1_CHL_05
- SAT1_CHL_06
- SAT1_CHL_07
- SAT1_CHL_1A
- SAT1_CHL_1B

## Data Sources

The system processes live chiller data from Sydney Airport, with data collection covering:
- October 2025 data
- November 2025 data
- Real-time performance metrics
- Operational parameters

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or support, please contact the development team.
