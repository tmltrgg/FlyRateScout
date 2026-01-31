import IATACodes as IC 
import APIRyanair as ryanair
import StandardFlightData as StDt
from datetime import datetime

class FlyRateScout:
    def __init__(self, departure_airports, arrival_airports, date_dep_range, date_arr_range, duration_range, people=1):   
        self.dep_airports = departure_airports
        self.arr_airports = arrival_airports
        self.date_dep = date_dep_range
        self.date_arr = date_arr_range
        self.duration = duration_range
        self.people = people

    def get_iata_codes(self):
        # IATA Codes für Startflughäfen
        iata_dep = IC.IATACodes(city=self.dep_airports).get_iata_for_cities()
        # IATA Codes für Zielflughäfen
        iata_arr = IC.IATACodes(city=self.arr_airports).get_iata_for_cities()    
        
        return StDt.extract_iata_codes(iata_dep), StDt.extract_iata_codes(iata_arr)

    def run(self):
        dep_codes, arr_codes = self.get_iata_codes()
        print(f"Suche Flüge von {dep_codes} nach {arr_codes}...")

        api = ryanair.RyanairAPI(
            start_iatas=dep_codes,
            dest_iatas=arr_codes,
            start_dates=self.date_dep,
            end_dates=self.date_arr,
            duration_range=self.duration,
            adult_count=self.people
        )
        
        raw_data = api.fetch_flights()
        flight_options = api.process_json_data(raw_data)
        
        return self._find_best_options(flight_options)
    
    def _find_best_options(self, flights):
        best_by_duration = {}

        for f in flights:
            # Preisberechnung
            p1 = f['Departure']['Price'] or 9999
            p2 = f['Arrival']['Price'] or 9999
            total = float(p1) + float(p2)
            
            # Dauer berechnen
            d1 = datetime.fromisoformat(f['Departure']['DateTime'])
            d2 = datetime.fromisoformat(f['Arrival']['DateTime'])
            days = (d2 - d1).days

            if days not in best_by_duration or total < best_by_duration[days]['total']:
                best_by_duration[days] = {
                    'total': total,
                    'currency': f['Departure']['Currency'],
                    'details': f
                }

        # Ausgabe formatieren
        output = []
        for days in sorted(best_by_duration.keys()):
            offer = best_by_duration[days]
            d = offer['details']
            txt = (f"Reisedauer: {days} Tage | Gesamtpreis: {offer['total']:.2f} {offer['currency']}\n"
                   f"  Hinflug: {d['Departure']['DateTime']} ({d['Departure']['Airport']})\n"
                   f"  Rückflug: {d['Arrival']['DateTime']} ({d['Arrival']['Airport']})\n")
            output.append(txt)
        
        return "\n".join(output) if output else "Keine passenden Flüge gefunden."

# Beispielaufruf (nur wenn Datei direkt ausgeführt wird)
if __name__ == "__main__":
    scout = FlyRateScout(
        departure_airports=["Berlin", "Nürnberg"],
        arrival_airports=["Faro", "Palma de Mallorca"],
        date_dep_range=["2025-09-07", "2025-09-10"],
        date_arr_range=["2025-09-14", "2025-09-21"],
        duration_range=[5, 10],
        people=1
    )
    print(scout.run())