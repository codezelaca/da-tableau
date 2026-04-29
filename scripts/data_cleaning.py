import pandas as pd
import numpy as np
import os
from datetime import datetime

def load_data(file_path):
    """Load raw Olympic data from CSV file"""
    print(f"Loading data from {file_path}...")
    try:
        df = pd.read_csv(file_path)
        print(f"✓ Data loaded successfully: {len(df):,} records")
        return df
    except FileNotFoundError:
        print(f"✗ Error: File not found at {file_path}")
        print("Please ensure the data file exists in the correct location.")
        return None
    except Exception as e:
        print(f"✗ Error loading data: {str(e)}")
        return None

def inspect_data(df):
    """Display basic information about the dataset"""
    print("\n" + "="*60)
    print("DATA INSPECTION")
    print("="*60)
    
    print(f"\nDataset Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    
    print("\nColumn Names and Types:")
    print(df.dtypes)
    
    print("\nMissing Values:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        'Missing Count': missing,
        'Percentage': missing_pct
    })
    print(missing_df[missing_df['Missing Count'] > 0])
    
    print("\nSample Data (first 3 rows):")
    print(df.head(3))
    
    return df

def handle_missing_values(df):
    """Handle missing values in the dataset"""
    print("\n" + "="*60)
    print("HANDLING MISSING VALUES")
    print("="*60)
    
    # Age: Fill with median
    if df['Age'].isnull().sum() > 0:
        age_median = df['Age'].median()
        df['Age'].fillna(age_median, inplace=True)
        print(f"✓ Age: Filled {df['Age'].isnull().sum()} missing values with median ({age_median})")
    
    # Height: Fill with median by sport
    if df['Height'].isnull().sum() > 0:
        height_before = df['Height'].isnull().sum()
        df['Height'] = df.groupby('Sport')['Height'].transform(
            lambda x: x.fillna(x.median())
        )
        # If still missing, fill with overall median
        df['Height'].fillna(df['Height'].median(), inplace=True)
        print(f"✓ Height: Filled {height_before} missing values with sport-specific median")
    
    # Weight: Fill with median by sport
    if df['Weight'].isnull().sum() > 0:
        weight_before = df['Weight'].isnull().sum()
        df['Weight'] = df.groupby('Sport')['Weight'].transform(
            lambda x: x.fillna(x.median())
        )
        # If still missing, fill with overall median
        df['Weight'].fillna(df['Weight'].median(), inplace=True)
        print(f"✓ Weight: Filled {weight_before} missing values with sport-specific median")
    
    # Medal: Replace NaN with 'NA' string
    if df['Medal'].isnull().sum() > 0:
        medal_before = df['Medal'].isnull().sum()
        df['Medal'].fillna('NA', inplace=True)
        print(f"✓ Medal: Replaced {medal_before} null values with 'NA'")
    
    return df

def remove_duplicates(df):
    """Remove duplicate records"""
    print("\n" + "="*60)
    print("REMOVING DUPLICATES")
    print("="*60)
    
    initial_count = len(df)
    
    # Remove duplicates based on athlete ID, Games, and Event
    df.drop_duplicates(subset=['ID', 'Games', 'Event'], inplace=True)
    
    duplicates_removed = initial_count - len(df)
    print(f"✓ Removed {duplicates_removed:,} duplicate records")
    print(f"  Remaining records: {len(df):,}")
    
    return df

def standardize_text(df):
    """Standardize text fields to consistent format"""
    print("\n" + "="*60)
    print("STANDARDIZING TEXT FIELDS")
    print("="*60)
    
    # Team names to title case
    if 'Team' in df.columns:
        df['Team'] = df['Team'].str.title()
        print("✓ Team: Converted to title case")
    
    # Sport names to title case
    if 'Sport' in df.columns:
        df['Sport'] = df['Sport'].str.title()
        print("✓ Sport: Converted to title case")
    
    # City names to title case
    if 'City' in df.columns:
        df['City'] = df['City'].str.title()
        print("✓ City: Converted to title case")
    
    # NOC codes to uppercase
    if 'NOC' in df.columns:
        df['NOC'] = df['NOC'].str.upper()
        print("✓ NOC: Converted to uppercase")
    
    # Sex to uppercase
    if 'Sex' in df.columns:
        df['Sex'] = df['Sex'].str.upper()
        print("✓ Sex: Converted to uppercase")
    
    return df

def validate_data(df):
    """Validate data ranges and consistency"""
    print("\n" + "="*60)
    print("DATA VALIDATION")
    print("="*60)
    
    issues = []
    
    # Age validation (reasonable range: 10-100)
    invalid_age = df[(df['Age'] < 10) | (df['Age'] > 100)]
    if len(invalid_age) > 0:
        issues.append(f"⚠ {len(invalid_age)} records with unrealistic age values")
    else:
        print("✓ Age values within valid range (10-100)")
    
    # Height validation (reasonable range: 120-230 cm)
    invalid_height = df[(df['Height'] < 120) | (df['Height'] > 230)]
    if len(invalid_height) > 0:
        issues.append(f"⚠ {len(invalid_height)} records with unrealistic height values")
    else:
        print("✓ Height values within valid range (120-230 cm)")
    
    # Weight validation (reasonable range: 25-220 kg)
    invalid_weight = df[(df['Weight'] < 25) | (df['Weight'] > 220)]
    if len(invalid_weight) > 0:
        issues.append(f"⚠ {len(invalid_weight)} records with unrealistic weight values")
    else:
        print("✓ Weight values within valid range (25-220 kg)")
    
    # Year validation (1896-2020)
    invalid_year = df[(df['Year'] < 1896) | (df['Year'] > 2020)]
    if len(invalid_year) > 0:
        issues.append(f"⚠ {len(invalid_year)} records with invalid year values")
    else:
        print("✓ Year values within valid range (1896-2020)")
    
    # Sex validation (M or F only)
    invalid_sex = df[~df['Sex'].isin(['M', 'F'])]
    if len(invalid_sex) > 0:
        issues.append(f"⚠ {len(invalid_sex)} records with invalid sex values")
    else:
        print("✓ Sex values are valid (M or F)")
    
    # Season validation (Summer or Winter only)
    invalid_season = df[~df['Season'].isin(['Summer', 'Winter'])]
    if len(invalid_season) > 0:
        issues.append(f"⚠ {len(invalid_season)} records with invalid season values")
    else:
        print("✓ Season values are valid (Summer or Winter)")
    
    # Medal validation
    valid_medals = ['Gold', 'Silver', 'Bronze', 'NA']
    invalid_medal = df[~df['Medal'].isin(valid_medals)]
    if len(invalid_medal) > 0:
        issues.append(f"⚠ {len(invalid_medal)} records with invalid medal values")
    else:
        print("✓ Medal values are valid")
    
    if issues:
        print("\nValidation Issues Found:")
        for issue in issues:
            print(f"  {issue}")
    
    return df

def add_derived_fields(df):
    """Add calculated fields that may be useful for analysis"""
    print("\n" + "="*60)
    print("ADDING DERIVED FIELDS")
    print("="*60)
    
    # Add Medal Count (1 for medal, 0 for no medal)
    df['Medal_Count'] = df['Medal'].apply(lambda x: 0 if x == 'NA' else 1)
    print("✓ Added Medal_Count field")
    
    # Add BMI (Body Mass Index) if height and weight exist
    if 'Height' in df.columns and 'Weight' in df.columns:
        df['BMI'] = df['Weight'] / ((df['Height'] / 100) ** 2)
        df['BMI'] = df['BMI'].round(2)
        print("✓ Added BMI field")
    
    # Add Decade
    df['Decade'] = (df['Year'] // 10) * 10
    print("✓ Added Decade field")
    
    # Add Age Group
    def categorize_age(age):
        if age < 18:
            return 'Youth'
        elif age < 25:
            return '18-24'
        elif age < 30:
            return '25-29'
        elif age < 35:
            return '30-34'
        else:
            return '35+'
    
    df['Age_Group'] = df['Age'].apply(categorize_age)
    print("✓ Added Age_Group field")
    
    return df

def generate_summary_stats(df):
    """Generate and display summary statistics"""
    print("\n" + "="*60)
    print("SUMMARY STATISTICS")
    print("="*60)
    
    print(f"\nTotal Athletes: {df['ID'].nunique():,}")
    print(f"Total Countries (NOC): {df['NOC'].nunique()}")
    print(f"Total Sports: {df['Sport'].nunique()}")
    print(f"Total Events: {df['Event'].nunique()}")
    print(f"Olympic Games: {df['Games'].nunique()}")
    print(f"Year Range: {df['Year'].min()} - {df['Year'].max()}")
    
    print(f"\nGender Distribution:")
    print(df['Sex'].value_counts())
    
    print(f"\nSeason Distribution:")
    print(df['Season'].value_counts())
    
    print(f"\nMedal Distribution:")
    print(df['Medal'].value_counts())
    
    print(f"\nTop 5 Countries by Participations:")
    print(df['NOC'].value_counts().head())
    
    print(f"\nTop 5 Sports by Participations:")
    print(df['Sport'].value_counts().head())
    
    print(f"\nAge Statistics:")
    print(df['Age'].describe())
    
    print(f"\nHeight Statistics (cm):")
    print(df['Height'].describe())
    
    print(f"\nWeight Statistics (kg):")
    print(df['Weight'].describe())

def save_cleaned_data(df, output_path):
    """Save cleaned data to CSV file"""
    print("\n" + "="*60)
    print("SAVING CLEANED DATA")
    print("="*60)
    
    try:
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save to CSV
        df.to_csv(output_path, index=False)
        
        file_size = os.path.getsize(output_path) / (1024 * 1024)  # Convert to MB
        print(f"✓ Data saved successfully to: {output_path}")
        print(f"  File size: {file_size:.2f} MB")
        print(f"  Total records: {len(df):,}")
        
        return True
    except Exception as e:
        print(f"✗ Error saving data: {str(e)}")
        return False

def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("OLYMPIC DATA CLEANING SCRIPT")
    print("="*60)
    print(f"Execution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Define file paths
    raw_data_path = 'data/raw/olympic_data.csv'
    processed_data_path = 'data/processed/cleaned_olympic_data.csv'
    
    # Load data
    df = load_data(raw_data_path)
    if df is None:
        print("\n✗ Script terminated due to data loading error.")
        return
    
    # Inspect data
    df = inspect_data(df)
    
    # Clean data
    df = handle_missing_values(df)
    df = remove_duplicates(df)
    df = standardize_text(df)
    df = validate_data(df)
    df = add_derived_fields(df)
    
    # Generate summary statistics
    generate_summary_stats(df)
    
    # Save cleaned data
    success = save_cleaned_data(df, processed_data_path)
    
    if success:
        print("\n" + "="*60)
        print("✓ DATA CLEANING COMPLETED SUCCESSFULLY")
        print("="*60)
        print(f"\nCleaned data is ready for Tableau analysis!")
        print(f"Import the file: {processed_data_path}")
    else:
        print("\n✗ DATA CLEANING FAILED")

if __name__ == "__main__":
    main()