from geopy.geocoders import Nominatim
import pgeocode
import database.crud as crud
from datetime import datetime, date

# create the encode for the string given
def create_encode(string, inc=0):
    if string is None:
        return False
    
    lis = string.split()
    if len(lis) >= 3:
        encode = lis[0][0:1+inc]
        for i in range(1, len(lis)):
            encode += lis[i][0]
    else:
        encode = string[0:3] + 'MC'
    encode = encode.upper()
    
    if crud.check_encode(encode=encode):
        encode = create_encode(string=string, inc = inc+1)
    return encode.upper()

# ✅ 
# function to generate the complaint id
def generate_complaint_id(pincode=None):
    '''must give the pincode of nearest MNC'''
    count = crud.get_count(pincode=pincode)
    return str(crud.get_encode(pincode=pincode))+str(count)

# ✅
# function to generate the pincode from latituded and longitude
def get_pincode_from_latlon(lat, lon):
    """
    Fetch pincode (postal code) from latitude and longitude using OpenStreetMap Nominatim API via geopy.
    Returns pincode as string, or None if not found.
    """
    # Validate latitude and longitude
    try:
        lat = float(lat)
        lon = float(lon)
        if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            print(f"Invalid coordinates: lat={lat}, lon={lon}")
            return None
    except (ValueError, TypeError):
        print(f"Invalid input: lat={lat}, lon={lon} must be numeric")
        return None

    try:
        # Initialize Nominatim geocoder
        geolocator = Nominatim(user_agent="MyApp/1.0 (contact: your-email@example.com)")
        
        # Perform reverse geocoding
        location = geolocator.reverse((lat, lon), timeout=5)
        
        if location is None:
            print(f"No data found for lat={lat}, lon={lon}")
            return None

        # Extract postcode if available
        pincode = location.raw.get("address", {}).get("postcode")
        if not pincode:
            print(f"No pincode found for lat={lat}, lon={lon}. Response: {location.raw}")
            return None

        return pincode

    except Exception as e:
        print(f"Error fetching pincode: {e}")
        return None
    # geolocator = Nominatim(user_agent="pincode_finder")
    
    # try:
    #     # Perform reverse geocoding
    #     location = geolocator.reverse((lat, lon), language="en")
        
    #     if location and location.raw.get("address"):
    #         # Extract postal code from address
    #         postal_code = location.raw["address"].get("postcode")
    #         if postal_code:
    #             return postal_code
    #         else:
    #             return "Postal code not found"
    #     else:
    #         return "Location not found"
            
    # except (GeocoderTimedOut, GeocoderServiceError) as e:
    #     return f"Error: {str(e)}"

# ✅
'''this will be helpful for admin'''
# function to generate encode for the location (ex. 'NH' for nashik)
def get_encode_from_pincode(pincode, present=False):
    '''the pincode must be perfect about the location of MNC, even 422002 and 422001 will generate different results'''
    nomi = pgeocode.Nominatim('IN')
    location = nomi.query_postal_code(str(pincode))
    
    if location is None or location.place_name is None:
        print(f"No data for pincode {pincode}")
        return None
    
    # place_name can be comma-separated if multiple locations
    city = location.place_name.split(',')[0].strip()
    district = location.county if hasattr(location, 'county') else ''

    if len(city) < 4 or (present and len(district) < 4):
        print(f"City or district too short: city={city}, district={district}")
        return None

    if not present:
        encode = city[0] + city[3]
    else:
        encode = city[0] + city[3] + (district[0] + district[3] if district else '')
    
    return encode.upper()

# ✅
# function to make the list of complaint dictionaries from the sql alchemy object
def sql_list(db_obj=None):
    if not db_obj:
        return []
    try:
        complaints = []
        for i in db_obj:
            user = crud.get_username(i.user_id) if not i.anonymous else 'Anonymous'
            # pincode = get_pincode_from_latlon(i.location_latitude, i.location_longitude) 
            now = date.today()
            is_old = (now - i.date).days > 45  # current limit is 3 days only, increase later on
            new = {
                'complaint_id':i.complaint_id,
                'user_id': user,
                'date': i.date.strftime("%d-%m-%Y"),
                # 'pincode': pincode,
                'anonymous':i.anonymous,
                'resolved':i.resolved,
                'votes':i.votes,
                'department':i.department,
                'nearby_mnc':crud.get_mnc(i.nearby_MNC),
                'location_latitude':i.location_latitude,
                'location_longitude':i.location_longitude,
                'is_old': is_old
            }
            complaints.append(new)
        return complaints
    except Exception as e:
        print(f'Unable to extract the info: {e} ')
        return []
    
# ✅
# function to make the list of complaint dictionaries from the mongo db object   
def mongo_list(db_obj=None):
    if not db_obj:
        print('Object missing')
        return []
    try:
        complaints = []
        for i in db_obj:
            new = {
                'complaint_id':i.complaint_id,
                'image_path':i.image_path,
                'description':i.description,
                'category':i.category.title()
            }
            complaints.append(new)
        return complaints
    except Exception as e:
        print(f'Unable to extract the info: {e} ')
        return []

# ✅ 
# function to get the list for map view
def get_view():
    try:
        points = []
        all_data = crud.get_complaints()
        for i in all_data:
            new = {
                'lat': float(i.location_latitude),
                "lon": float(i.location_longitude),
                'votes': i.votes,
                'resolved': bool(i.resolved),
                'label': i.complaint_id
            }
            points.append(new)
        return points
    except Exception as e:
        print('Error: {e}')
        return []

# ✅
# to get dict of the data form sql and mongo both
def get_data():
    try:
        obj1 = crud.get_all_complaints()
        obj2 = crud.mongo_get_all_complaints()
        sql = sql_list(db_obj=obj1)
        mongo = mongo_list(db_obj=obj2)
        mongo_dict = {item['complaint_id']: item for item in mongo}
        merged = []
        for sql_item in sql:
            cid = sql_item['complaint_id']
            if cid in mongo_dict:
                # Combine both dictionaries
                combined = {**sql_item, **mongo_dict[cid]}
                merged.append(combined)
        return merged
    
    except Exception as e:
        print(f'Error: {e}')
        return []


# for sorting according to the date
def sort_complaints_by_date(complaints, ascending=True):
    return sorted(
        complaints,
        key=lambda x: datetime.strptime(x['date'], "%d-%m-%Y"),
        reverse=not ascending
    )

# for sorting according to resolved status
def sort_complaints_by_resolved(complaints, resolved_first=True):
    return sorted(
        complaints,
        key=lambda x: x['resolved'],
        reverse=resolved_first   # True → Resolved first, False → Unresolved first
    )

# for sorting according alphabetically
import re
def sort_complaints_by_id(complaints, ascending=True):
    def split_id(cid):
        # Split into alpha prefix + numeric suffix
        match = re.match(r'([A-Za-z]+)(\d+)', cid)
        if match:
            prefix, number = match.groups()
            return (prefix, int(number))  # sort by prefix first, then number
        return (cid, 0)
    
    return sorted(
        complaints,
        key=lambda x: split_id(x['complaint_id']),
        reverse=not ascending
    )


# dont touch, not done yet
# mnc and there complaints count
def mnc_and_number_of_complaints(mnc=None):
    try:
        if mnc is None:
            output = [ (i[0], crud.get_count(i[0])-1) for i in crud.get_all_mnc_names_and_contact()]
        else:
            output = (mnc, crud.get_count(work_at=mnc)-1)
        return output
    
    except Exception as e:
        print('Error at mnc and number counting', e)
        return []