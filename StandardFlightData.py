from datetime import datetime, timedelta
from typing import List, Union, Optional

def ensure_list(data: Union[str, List, None]) -> List:
    """Stellt sicher, dass die Eingabe als Liste zurückgegeben wird."""
    if data is None:
        return []
    if isinstance(data, list):
        return data
    return [data]

def standardized_date_list(date_list: List[str]) -> List[Optional[str]]:
    """
    Konvertiert verschiedene Datumsformate in das Format YYYY-MM-DD.
    """
    standardized = []
    possible_formats = [
        "%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d",
        "%b %d %Y", "%d %b %Y", "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"
    ]

    for date_str in date_list:
        if not date_str or not str(date_str).strip():
            standardized.append(None)
            continue
        
        cleaned_str = str(date_str).strip()
        parsed_date = None
        
        for fmt in possible_formats:
            try:
                parsed_date = datetime.strptime(cleaned_str, fmt)
                break
            except ValueError:
                continue
        
        if parsed_date:
            standardized.append(parsed_date.strftime("%Y-%m-%d"))
        else:
            standardized.append(cleaned_str) # Fallback
            
    return standardized

def generate_date_range(start_date_str: str, end_date_str: str) -> List[str]:
    """Erstellt eine Liste aller Tage zwischen Start- und Enddatum."""
    try:
        start = datetime.strptime(start_date_str, "%Y-%m-%d")
        end = datetime.strptime(end_date_str, "%Y-%m-%d")
    except ValueError:
        return []

    if start > end:
        start, end = end, start

    date_list = []
    current = start
    while current <= end:
        date_list.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)
    return date_list

def extract_iata_codes(city_data_list: List[dict]) -> List[str]:
    """Extrahiert IATA Codes aus der Rückgabe der IATACodes Klasse."""
    iata_codes = []
    if city_data_list:
        for entry in city_data_list:
            # Das Dictionary hat das Format { 'IATA': ['City', 'AirportName'] }
            iata_codes.extend(entry.keys())
    return iata_codes