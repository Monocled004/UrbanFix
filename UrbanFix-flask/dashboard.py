import database.crud as crud
from datetime import datetime

# to get the total number of complaints
def total_complaints():
    try:
        total = crud.get_complaint_count()
        return total
    except Exception as e:
        print(f'Error in fetching total complaints: {e}')
        return 0
    
# to get the total number of resolved complaints
def resolved_complaints():
    try:
        total = crud.get_complaint_count(resolved=1)
        return total
    except Exception as e:
        print(f'Error in fetching resolved complaints: {e}')
        return 0

# to get total votes counts
def total_votes():
    try:
        total = crud.get_total_votes()
        return total
    except Exception as e:
        print(f'Error in fetching total votes: {e}')
        return 0
    
# to get complaint with highest votes
def top_complaint():
    try:
        complaint = crud.get_top_complaint()
        return complaint
    except Exception as e:
        print(f'Error in fetching top complaint: {e}')
        return None
    
# to get complaints by department
def dept_complaints(department):
    try:
        total = crud.get_complaint_count(department=department)
        return total
    except Exception as e:
        print(f'Error in fetching department complaints: {e}')
        return 0

# to get department wise resolved complaints
def dept_resolved_complaints(department):
    try:
        total = crud.get_complaint_count(department=department, resolved=1)
        return total
    except Exception as e:
        print(f'Error in fetching department resolved complaints: {e}')
        return 0

# to get complaints by mnc
def mnc_complaints(mnc):
    try:
        total = crud.get_complaint_count(nearby_MNC=mnc)
        return total
    except Exception as e:
        print(f'Error in fetching mnc complaints: {e}')
        return 0
    
# to get mnc wise resolved complaints
def mnc_resolved_complaints(mnc):
    try:
        total = crud.get_complaint_count(nearby_MNC=mnc, resolved=1)
        return total
    except Exception as e:
        print(f'Error in fetching mnc resolved complaints: {e}')
        return 0

# to get complaints by year/month
def time_complaints(year=None, month=None):
    try:
        # limits for days, date and year
        min_year, max_year  = 2021, datetime.now().year
        min_month, max_month  = 1, 12
        min_day, max_day = 1, 31

        if month is None and year is None:
            # if no month and year provided, get complaints for last 5 years
            labels = list(range(max_year-4, max_year+1))
            counts = [crud.get_complaint_time(year=y) for y in labels]
        elif year is not None and month is None:
            # if year provided but no month, get complaints for each month of that year
            if year < min_year or year > max_year:
                raise ValueError(f'Year must be between {min_year} and {max_year}')
            labels = list(range(1, 13))
            counts = [crud.get_complaint_time(year=year, month=m) for m in labels]
        elif year is None and month is not None:
            # if month provided but no year, get complaints for that month in last 5 years
            if month < min_month or month > max_month:
                raise ValueError(f'Month must be between {min_month} and {max_month}')
            labels = list(range(max_year-4, max_year+1))
            counts = [crud.get_complaint_time(year=y, month=month) for y in labels]
        else:
            # if both year and month provided, get complaints for each day of that month in that year
            if year < min_year or year > max_year:
                raise ValueError(f'Year must be between {min_year} and {max_year}')
            if month < min_month or month > max_month:
                raise ValueError(f'Month must be between {min_month} and {max_month}')
            # determine number of days in the month
            if month in [1, 3, 5, 7, 8, 10, 12]:
                num_days = 31
            elif month in [4, 6, 9, 11]:
                num_days = 30
            elif month == 2:
                # check for leap year
                if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                    num_days = 29
                else:
                    num_days = 28
            labels = list(range(1, num_days+1))
            counts = [crud.get_complaint_time(year=year, month=month, day=d) for d in labels]

        return labels, counts
    
    except Exception as e:
        print(f'Error in fetching time based complaints: {e}')
        return 0
    
# 