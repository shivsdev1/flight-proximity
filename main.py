from FlightRadar24 import FlightRadar24API
from plyer import notification
import math
import time

fr = FlightRadar24API()

code = input("Airport ICAO: ").upper()
lat = float(input("Lat: "))
lon = float(input("Lon: "))
radius = 20  # km

seen = set()

 #the box for searching 
lat_offset = radius / 111
lon_offset = radius / (111 * math.cos(math.radians(lat)))

north = lat + lat_offset
south = lat - lat_offset
west = lon - lon_offset
east = lon + lon_offset

bounds = f"{north},{south},{west},{east}"
 # textbook implementation of haversine 
def get_distance(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
  
    dist = R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return dist

print(f"Watching for flights near {code} ({radius}km radius)")
while True:
    try:
        flights = fr.get_flights(bounds=bounds)
        
        for flight in flights:
            if flight.latitude is None or flight.longitude is None:
                continue
                
            dist = get_distance(lat, lon, flight.latitude, flight.longitude)
            
            if dist <= radius and flight.id not in seen:
                name = flight.callsign if flight.callsign else "unknown"
                msg = f"{name} - {round(dist,1)}km from {code}"
                
                notification.notify(title="plane nearby", message=msg, timeout=5)
                print(msg)
                seen.add(flight.id)
                
        if len(seen) > 67: # yeah why not 
            seen.clear()
            
    except Exception as e:
        print(f"{e}")
        
    time.sleep(5)
