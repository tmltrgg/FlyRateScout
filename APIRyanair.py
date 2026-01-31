import requests
import StandardFlightData as StDt
from datetime import datetime
from typing import List, Dict, Any

class RyanairAPI:
    
    BASE_URL = "https://www.ryanair.com/api/farfnd/v4/roundTripFares"
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.5',
    }

    def __init__(self, start_iatas: List[str], dest_iatas: List[str], 
                 start_dates: List[str], end_dates: List[str], 
                 duration_range: List[int], adult_count: int = 1):
        
        self.starts = StDt.ensure_list(start_iatas)
        self.dests = StDt.ensure_list(dest_iatas)
        self.adults = str(adult_count)
        
        # Datumsbereiche generieren
        p_starts = StDt.standardized_date_list(StDt.ensure_list(start_dates))
        p_ends = StDt.standardized_date_list(StDt.ensure_list(end_dates))
        
        self.outbound_range = self._build_range(p_starts)
        self.inbound_range = self._build_range(p_ends)
        
        if len(duration_range) != 2:
            raise ValueError("Duration muss [min, max] sein.")
        self.min_dur, self.max_dur = sorted(duration_range)

    def _build_range(self, dates):
        if len(dates) == 1 and dates[0]:
            return StDt.generate_date_range(dates[0], dates[0])
        elif len(dates) == 2 and all(dates):
            return StDt.generate_date_range(dates[0], dates[1])
        return []

    def fetch_flights(self) -> List[Dict]:
        results = []
        
        # Iteriere durch alle Kombinationen
        for dest in self.dests:
            for start in self.starts:
                for date_out in self.outbound_range:
                    
                    dt_out = datetime.strptime(date_out, "%Y-%m-%d")

                    for date_in in self.inbound_range:
                        dt_in = datetime.strptime(date_in, "%Y-%m-%d")
                        
                        if dt_in < dt_out:
                            continue
                        
                        trip_days = (dt_in - dt_out).days
                        if not (self.min_dur <= trip_days <= self.max_dur):
                            continue

                        # API Request Parameter
                        params = {
                            'departureAirportIataCode': start,
                            'arrivalAirportIataCode': dest,
                            'outboundDepartureDateFrom': date_out,
                            'outboundDepartureDateTo': date_out,
                            'inboundDepartureDateFrom': date_in,
                            'inboundDepartureDateTo': date_in,
                            'durationFrom': 1, # API requirement
                            'durationTo': 365,
                            'market': 'en-gb',
                            'adultPaxCount': self.adults,
                            'searchMode': 'ALL'
                        }
                        
                        try:
                            # Timeout erhöht für Stabilität
                            response = requests.get(self.BASE_URL, headers=self.HEADERS, params=params, timeout=10)
                            response.raise_for_status()
                            data = response.json()
                            if data.get('fares'):
                                results.append(data)
                        except Exception as e:
                            # Fehler loggen, aber nicht abbrechen
                            print(f"Fehler bei Anfrage ({start}-{dest} am {date_out}): {e}")
                            
        return results

    def process_json_data(self, raw_data):
        clean_flights = []
        for entry in raw_data:
            for fare in entry.get("fares", []):
                outbound = fare.get("outbound")
                inbound = fare.get("inbound")
                
                if outbound and inbound:
                    clean_flights.append({
                        'Departure': {
                            'Airport': outbound.get("departureAirport", {}).get("iataCode"),
                            'DateTime': outbound.get("departureDate"),
                            'Price': outbound.get("price", {}).get("value"),
                            'Currency': outbound.get("price", {}).get("currencySymbol")
                        },
                        'Arrival': {
                            'Airport': inbound.get("departureAirport", {}).get("iataCode"),
                            'DateTime': inbound.get("departureDate"),
                            'Price': inbound.get("price", {}).get("value"),
                            'Currency': inbound.get("price", {}).get("currencySymbol")
                        }
                    })
        return clean_flights