"""
NSW Property Sales Information (PSI) Data Models

This module contains dataclasses representing the different record types
found in NSW PSI DAT files according to the Data Elements V3 specification.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class SaleRecordFile:
    """Header record (A) - File metadata
    
    Contains metadata about the PSI data file including district code,
    file type, extraction datetime, and system information.
    """
    record_type: str
    file_type: str
    district_code: str
    extract_datetime: str
    system: str
    reserved: str = ""


@dataclass  
class SalePropertyDetails:
    """Property sale record (B) - Main sale information
    
    Contains comprehensive details about each property sale including
    property identifiers, address components, dates, price, and various
    codes related to the nature and purpose of the property.
    """
    record_type: str
    district_code: str
    property_id: str
    sale_counter: str
    extract_datetime: str
    property_name: str
    unit_number: str
    house_number: str
    street_name: str
    locality: str
    postcode: str
    property_type: str
    area: str
    contract_date: str
    settlement_date: str
    purchase_price: str
    zoning: str
    nature_of_property: str
    primary_purpose: str
    strata_lot_number: str
    component_code: str
    sale_code: str
    interest_of_sale: str
    dealing_number: str
    reserved: str = ""


@dataclass
class SalePropertyLegalDescription:
    """Legal description record (C) - Property identifiers
    
    Provides the legal description of the property including
    identifiers and the legal description text.
    """
    record_type: str
    district_code: str
    property_id: str
    sale_counter: str
    extract_datetime: str
    legal_description: str
    reserved: str = ""


@dataclass
class SaleParticipant:
    """Party record (D) - Purchaser/Vendor information
    
    Contains information about parties involved in the transaction,
    such as the party type (Purchaser 'P' or Vendor 'V') and
    associated details including name and address information.
    """
    record_type: str
    district_code: str
    property_id: str
    sale_counter: str
    extract_datetime: str
    party_type: str  # 'P' for Purchaser, 'V' for Vendor
    party_name: str
    care_of: str
    address_1: str
    address_2: str
    address_3: str
    reserved: str = ""
