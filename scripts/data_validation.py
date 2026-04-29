import pandas as pd
import os

def validate_data():
    file_path = 'data/processed/cleaned_olympic_data.csv'
    
    # Check if the cleaned file exists
    if not os.path.exists(file_path):
        print(f'Error: Output file not found at {file_path}. Please run data_cleaning.py first.')
        return False
        
    print(f'Found cleaned data at {file_path}. Validating...')
    df = pd.read_csv(file_path)
    
    # Validation 1: Check for expected columns
    expected_columns = [
        'ID', 'Name', 'Sex', 'Age', 'Height', 'Weight', 'Team', 
        'NOC', 'Games', 'Year', 'Season', 'City', 'Sport', 'Event', 'Medal'
    ]
    missing_cols = [col for col in expected_columns if col not in df.columns]
    
    if missing_cols:
        print(f'Error: Missing expected columns: {missing_cols}')
        return False
    print('Pass: All expected columns are present.')
    
    # Validation 2: Check for missing values in critical columns
    critical_cols = ['Age', 'Height', 'Weight']
    missing_critical = df[critical_cols].isnull().sum()
    
    if missing_critical.sum() > 0:
        print('Warning: Found missing values in critical physical attributes:')
        print(missing_critical[missing_critical > 0])
    else:
        print('Pass: No missing values in Age, Height, or Weight.')
        
    # Validation 3: Check for duplicate records
    duplicates = df.duplicated(subset=['ID', 'Games', 'Event']).sum()
    if duplicates > 0:
        print(f'Warning: Found {duplicates} duplicate records for the same athlete in the same event.')
    else:
        print('Pass: No duplicate event records per athlete.')
        
    print('-' * 30)
    print('Data validation completed successfully!')
    print(f'Total valid records: {len(df)}')
    return True

if __name__ == r'__main__':
    validate_data()
