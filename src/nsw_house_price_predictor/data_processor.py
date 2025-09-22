"""
NSW Property Sales Information (PSI) Data Processor

This module contains functions for processing and normalizing parsed PSI data,
including data type conversions, address formatting, and data quality checks.
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Any


def normalize_sales_data(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Normalize the sales data according to NSW PSI Data Elements specification
    
    Args:
        sales_df: DataFrame containing property sales data (B records)
        
    Returns:
        DataFrame with normalized data types and additional computed fields
    """
    df = sales_df.copy()
    
    print("Normalizing sales data...")
    
    # 1. Convert dates from YYYYMMDD format to datetime
    date_fields = ['contract_date', 'settlement_date']
    for field in date_fields:
        print(f"Converting {field} to datetime...")
        # Handle empty dates
        df[field + '_normalized'] = pd.to_datetime(
            df[field].replace('', None), 
            format='%Y%m%d', 
            errors='coerce'
        )
    
    # 2. Convert purchase_price to numeric (remove any non-numeric characters)
    print("Converting purchase_price to numeric...")
    df['purchase_price_normalized'] = pd.to_numeric(
        df['purchase_price'].replace('', None), 
        errors='coerce'
    )
    
    # 3. Create full address
    print("Creating full address...")
    address_parts = []
    for _, row in df.iterrows():
        parts = []
        if row['unit_number']: 
            parts.append(f"Unit {row['unit_number']}")
        if row['house_number']: 
            parts.append(row['house_number'])
        if row['street_name']: 
            parts.append(row['street_name'])
        if row['locality']: 
            parts.append(row['locality'])
        if row['postcode']: 
            parts.append(row['postcode'])
        address_parts.append(', '.join(parts))
    
    df['full_address'] = address_parts
    
    # 4. Handle property_type codes (these are numeric codes that map to descriptions)
    print("Processing property type codes...")
    df['property_type_code'] = pd.to_numeric(df['property_type'], errors='coerce')
    
    # 5. Clean and normalize text fields
    text_fields = ['locality', 'street_name', 'nature_of_property', 'primary_purpose']
    for field in text_fields:
        if field in df.columns:
            df[field + '_clean'] = df[field].str.strip().str.title()
    
    # 6. Convert postcode to numeric
    df['postcode_numeric'] = pd.to_numeric(df['postcode'], errors='coerce')
    
    return df


def create_dataframes_from_parsed_data(parsed_data: Dict[str, List[Any]]) -> Dict[str, pd.DataFrame]:
    """Convert parsed DAT data to pandas DataFrames
    
    Args:
        parsed_data: Dictionary containing lists of parsed record objects
        
    Returns:
        Dictionary of DataFrames keyed by record type
    """
    dataframes = {}
    
    for record_type, records in parsed_data.items():
        if records:  # Only create DataFrame if we have data
            # Convert dataclass objects to dictionaries
            records_dict = [record.__dict__ for record in records]
            df = pd.DataFrame(records_dict)
            dataframes[record_type] = df
            print(f"Created DataFrame for {record_type} records: {len(df)} rows, {len(df.columns)} columns")
    
    return dataframes


def validate_data_quality(df: pd.DataFrame, record_type: str) -> Dict[str, Any]:
    """Validate data quality for a DataFrame
    
    Args:
        df: DataFrame to validate
        record_type: Type of records ('A', 'B', 'C', 'D')
        
    Returns:
        Dictionary containing data quality metrics
    """
    quality_report = {
        'record_type': record_type,
        'total_records': len(df),
        'missing_values': {},
        'data_types': {},
        'unique_counts': {}
    }
    
    # Check missing values
    for col in df.columns:
        missing_count = df[col].isna().sum() + (df[col] == '').sum()
        quality_report['missing_values'][col] = {
            'count': missing_count,
            'percentage': (missing_count / len(df)) * 100
        }
        
        # Data types
        quality_report['data_types'][col] = str(df[col].dtype)
        
        # Unique value counts for categorical fields
        if df[col].dtype == 'object':
            quality_report['unique_counts'][col] = df[col].nunique()
    
    return quality_report


def merge_related_records(sales_df: pd.DataFrame, legal_df: pd.DataFrame = None, 
                         participants_df: pd.DataFrame = None) -> pd.DataFrame:
    """Merge related records (B, C, D) into a unified dataset
    
    Args:
        sales_df: DataFrame with property sales (B records)
        legal_df: DataFrame with legal descriptions (C records)
        participants_df: DataFrame with participants (D records)
        
    Returns:
        Merged DataFrame with all related information
    """
    result_df = sales_df.copy()
    
    # Merge with legal descriptions (C records)
    if legal_df is not None and not legal_df.empty:
        # Create merge key on result_df (not original sales_df)
        result_df['merge_key'] = result_df['property_id'] + '_' + result_df['sale_counter']
        legal_df_copy = legal_df.copy()
        legal_df_copy['merge_key'] = legal_df_copy['property_id'] + '_' + legal_df_copy['sale_counter']
        
        result_df = result_df.merge(
            legal_df_copy[['merge_key', 'legal_description']], 
            on='merge_key', 
            how='left'
        )
    
    # For participants, we might want to pivot or aggregate since there can be multiple per sale
    if participants_df is not None and not participants_df.empty:
        # Ensure result_df has merge_key (create it if not already present)
        if 'merge_key' not in result_df.columns:
            result_df['merge_key'] = result_df['property_id'] + '_' + result_df['sale_counter']
            
        participants_df_copy = participants_df.copy()
        participants_df_copy['merge_key'] = participants_df_copy['property_id'] + '_' + participants_df_copy['sale_counter']
        
        # Separate purchasers and vendors
        purchasers = participants_df_copy[participants_df_copy['party_type'] == 'P']
        vendors = participants_df_copy[participants_df_copy['party_type'] == 'V']
        
        if not purchasers.empty:
            # Take first purchaser if multiple
            purchaser_info = purchasers.groupby('merge_key').first().reset_index()
            purchaser_info = purchaser_info.add_suffix('_purchaser').rename(columns={'merge_key_purchaser': 'merge_key'})
            result_df = result_df.merge(purchaser_info[['merge_key', 'party_name_purchaser']], 
                                      on='merge_key', how='left')
        
        if not vendors.empty:
            # Take first vendor if multiple
            vendor_info = vendors.groupby('merge_key').first().reset_index()
            vendor_info = vendor_info.add_suffix('_vendor').rename(columns={'merge_key_vendor': 'merge_key'})
            result_df = result_df.merge(vendor_info[['merge_key', 'party_name_vendor']], 
                                      on='merge_key', how='left')
    
    return result_df
