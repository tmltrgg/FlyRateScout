import csv
from pathlib import Path
from typing import List, Dict, Optional
import Levenshtein 

class IATACodes:
    """
    Benötigt 'countries.csv' und 'airports.csv' im selben Verzeichnis.
    """
    def __init__(self, country: str = None, city: Union[str, List[str]] = None):
        self.country = country
        self.city = city
        self.base_dir = Path(__file__).parent

    def _read_csv(self, filename: str) -> List[Dict]:
        file_path = self.base_dir.joinpath(filename)
        if not file_path.exists():
            print(f"Warnung: {filename} nicht gefunden.")
            return []
        
        try:
            with file_path.open(encoding='utf8') as f:
                reader = csv.DictReader(f, quoting=csv.QUOTE_NONNUMERIC)
                return list(reader)
        except Exception as e:
            print(f"Fehler beim Lesen von {filename}: {e}")
            return []

    def _get_country_code(self, threshold: int = 2) -> Optional[str]:
        data = self._read_csv('countries.csv')
        if not data or not self.country:
            return None

        # 1. Exakter Match
        for row in data:
            if row.get('country', '').lower() == self.country.lower():
                return row.get('country_code')

        # 2. Fuzzy Match (Levenshtein)
        best_match = None
        min_dist = float('inf')

        for row in data:
            dist = Levenshtein.distance(self.country.lower(), row.get('country', '').lower())
            if dist <= threshold and dist < min_dist:
                min_dist = dist
                best_match = row

        return best_match['country_code'] if best_match else None

    def get_iata_for_country(self) -> List[Dict]:
        country_code = self._get_country_code()
        if not country_code:
            return []

        airports = self._read_csv('airports.csv')
        results = []
        
        for row in airports:
            if row.get('country', '').lower() == country_code.lower():
                results.append({
                    row['iata']: [row['city'], row['name']]
                })
        return results

    def get_iata_for_cities(self, threshold: int = 1) -> List[Dict]:
        if not self.city:
            return []
        
        cities = self.city if isinstance(self.city, list) else [self.city]
        airports = self._read_csv('airports.csv')
        results = []

        for target_city in cities:
            target_clean = target_city.lower()
            for row in airports:
                row_city = row.get('city', '').lower()
                
                # Exakter Match oder Fuzzy Match
                is_match = row_city == target_clean
                if not is_match:
                    is_match = Levenshtein.distance(target_clean, row_city) <= threshold
                
                if is_match and row.get('iata'):
                    results.append({
                        row['iata']: [row['city'], row['name']]
                    })
        return results