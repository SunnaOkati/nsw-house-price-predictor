"""
NSW Property Sales Information (PSI) Parser

This module contains functions for parsing NSW PSI DAT files from ZIP archives
and converting them into structured data using the models defined in models.py.
"""

import zipfile
from typing import Dict, List, Union
from pathlib import Path

from .models import (
    SaleRecordFile,
    SalePropertyDetails, 
    SalePropertyLegalDescription,
    SaleParticipant
)


def parse_dat_file(zip_path: Union[str, Path], dat_filename: str) -> Dict[str, List]:
    """Parse a DAT file from a ZIP archive into structured records
    
    Args:
        zip_path: Path to the ZIP file containing the DAT file
        dat_filename: Name of the DAT file within the ZIP archive
        
    Returns:
        Dictionary with keys 'A', 'B', 'C', 'D' containing lists of parsed records
        
    Raises:
        FileNotFoundError: If the ZIP file or DAT file doesn't exist
        zipfile.BadZipFile: If the ZIP file is corrupted
    """
    
    # Store records by type
    records = {
        'A': [],  # File headers
        'B': [],  # Property sales
        'C': [],  # Legal descriptions  
        'D': []   # Participants
    }
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        with zip_ref.open(dat_filename) as dat_file:
            for line_num, line in enumerate(dat_file, 1):
                try:
                    line = line.decode('utf-8').strip()
                    if not line:
                        continue
                        
                    fields = line.split(';')
                    record_type = fields[0] if fields else ''
                    
                    # Parse each record type into its dataclass
                    if record_type == 'A' and len(fields) >= 6:
                        record = SaleRecordFile(
                            record_type=fields[0],
                            file_type=fields[1],
                            district_code=fields[2], 
                            extract_datetime=fields[3],
                            system=fields[4],
                            reserved=fields[5] if len(fields) > 5 else ""
                        )
                        records['A'].append(record)
                        
                    elif record_type == 'B' and len(fields) >= 24:
                        record = SalePropertyDetails(
                            record_type=fields[0],
                            district_code=fields[1],
                            property_id=fields[2],
                            sale_counter=fields[3],
                            extract_datetime=fields[4],
                            property_name=fields[5],
                            unit_number=fields[6],
                            house_number=fields[7],
                            street_name=fields[8],
                            locality=fields[9],
                            postcode=fields[10],
                            property_type=fields[11],
                            area=fields[12],
                            contract_date=fields[13],
                            settlement_date=fields[14],
                            purchase_price=fields[15],
                            zoning=fields[16],
                            nature_of_property=fields[17],
                            primary_purpose=fields[18],
                            strata_lot_number=fields[19],
                            component_code=fields[20],
                            sale_code=fields[21],
                            interest_of_sale=fields[22],
                            dealing_number=fields[23],
                            reserved=fields[24] if len(fields) > 24 else ""
                        )
                        records['B'].append(record)
                        
                    elif record_type == 'C' and len(fields) >= 6:
                        record = SalePropertyLegalDescription(
                            record_type=fields[0],
                            district_code=fields[1],
                            property_id=fields[2],
                            sale_counter=fields[3],
                            extract_datetime=fields[4],
                            legal_description=fields[5],
                            reserved=fields[6] if len(fields) > 6 else ""
                        )
                        records['C'].append(record)
                        
                    elif record_type == 'D' and len(fields) >= 11:
                        record = SaleParticipant(
                            record_type=fields[0],
                            district_code=fields[1],
                            property_id=fields[2],
                            sale_counter=fields[3],
                            extract_datetime=fields[4],
                            party_type=fields[5],
                            party_name=fields[6],
                            care_of=fields[7],
                            address_1=fields[8],
                            address_2=fields[9],
                            address_3=fields[10],
                            reserved=fields[11] if len(fields) > 11 else ""
                        )
                        records['D'].append(record)
                        
                except (UnicodeDecodeError, IndexError) as e:
                    print(f"Error parsing line {line_num}: {e}")
                    continue
    
    return records


def analyze_dat_structure(zip_path: Union[str, Path], dat_filename: str) -> Dict[str, Dict]:
    """Analyze the structure of a DAT file to understand record types and counts
    
    Args:
        zip_path: Path to the ZIP file containing the DAT file
        dat_filename: Name of the DAT file within the ZIP archive
        
    Returns:
        Dictionary with record type analysis including counts and sample data
    """
    record_types = {}
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        with zip_ref.open(dat_filename) as dat_file:
            for line_num, line in enumerate(dat_file, 1):
                try:
                    line = line.decode('utf-8').strip()
                    if line:
                        # Split by semicolon and get record type (first field)
                        fields = line.split(';')
                        record_type = fields[0] if fields else 'UNKNOWN'
                        
                        if record_type not in record_types:
                            record_types[record_type] = {
                                'count': 0,
                                'field_count': len(fields),
                                'sample_line': line,
                                'line_number': line_num
                            }
                        record_types[record_type]['count'] += 1
                        
                        # Stop after analyzing first 100 lines to get a sample
                        if line_num >= 100:
                            break
                            
                except UnicodeDecodeError:
                    continue
    
    return record_types
