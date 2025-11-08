from database.db_models import Profile, Complaint, Employee, MNC, Mongo_Complaint, Votes, Admin
from database.connect import SessionLocal
from sqlalchemy import update, or_, func



''' FOR PROFILE TABLE MANAGEMENT..........................................................................'''

# creating a new account (For sign up page)
def new_user(phone=None, email=None, password=None):
    """
    Create a new user account.
    At least one of phone or email must be provided.
    Password is mandatory.
    """
    if not (phone or email):
        print("Error: Provide at least email or phone.")
        return

    if not password:
        print("Error: Password is required.")
        return

    session = SessionLocal()
    try:
        # Check if the user already exists
        query = session.query(Profile)
        if phone:
            if query.filter(Profile.mobile == phone).first():
                print("Error: Phone number already registered.")
                return
        if email:
            if query.filter(Profile.email == email).first():
                print("Error: Email already registered.")
                return

        # Create new account
        user = Profile(mobile=phone, email=email, password=password)
        session.add(user)
        session.commit()
        print("User created successfully!")

    except Exception as e:
        session.rollback()
        print(f"Error occurred: {e}")

    finally:
        session.close()

# verifying the login credentials (For login page)
def verify_user(identifier=None, password=None):
    """
    Login a user using email or phone (identifier).
    Password must match the stored password.
    """
    if not identifier:
        print("Error: Provide email or phone to login.")
        return False

    if not password:
        print("Error: Password is required.")
        return False

    session = SessionLocal()
    try:
        # Check if identifier is email or phone
        user = session.query(Profile).filter(
            (Profile.email == identifier) | (Profile.mobile == identifier)
        ).first()

        if not user:
            print("Error: User not found.")
            return False

        # Verify password
        if user.password != password:
            print("Error: Incorrect password.")
            return False

        print("Login successful!")
        return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# check for the user
def check_user(identifier=None):
    """
    returns True if no user exist, so that we can generate a new user by calling new_user()
    """
    if not identifier:
        print("Error: Provide email or phone to login.")
        return False

    session = SessionLocal()
    try:
        # Check if identifier is email or phone
        user = session.query(Profile).filter(
            (Profile.email == identifier) | (Profile.mobile == identifier)
        ).first()

        if not user:
            return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# get user id from the login credentials
def get_user_id(identifier=None):
    
    """
    returns True if no user exist, so that we can generate a new user by calling new_user()
    """
    if not identifier:
        print("Error: Provide email or phone.")
        return False

    session = SessionLocal()
    try:
        # Check if identifier is email or phone
        user = session.query(Profile.id).filter(
            (Profile.email == identifier) | (Profile.mobile == identifier)
        ).first()

        if user:
            return user

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# get username from the id
def get_username(user_id=None):
    if not user_id:
        print("Error: Provide user id.")
        return None

    session = SessionLocal()
    try:
        user = session.query(Profile).filter(Profile.id == user_id).first()
        if user:
            if user.mobile:
                return user.mobile
            elif user.email:
                return user.email
            else:
                return "Anonymous"
        else:
            print("Error: User not found.")
            return None

    except Exception as e:
        print(f"Error occurred: {e}")
        return None

    finally:
        session.close()


''' FOR EMPLOYEE TABLE MANAGEMENT.........................................................................'''

# creating a new employee
def new_employee(email=None, password=None, work_at=None, department=None):
    """
    Create a new employee account.
    Email must be provided.
    Password is mandatory.
    """
    if not (email):
        print("Error: Provide at least email or phone.")
        return

    if not password:
        print("Error: Password is required.")
        return

    if not work_at:
        print("Error: Password is required.")
        return
    
    if not department:
        print("Error: Password is required.")
        return

    session = SessionLocal()
    try:
        # Check if the user already exists
        query = session.query(Employee)
        if email:
            if query.filter(Employee.email == email).first():
                print("Error: Email already registered.")
                return

        # Create new account
        user = Employee(email=email, password=password, work_at=work_at, department=department)
        session.add(user)
        session.commit()
        print("User created successfully!")

    except Exception as e:
        session.rollback()
        print(f"Error occurred: {e}")

    finally:
        session.close()

# verify the employee crerdentials
def verify_employee(identifier=None, password=None, work_at=None, department=None):
    """
    Login a user using email or phone (identifier).
    Password must match the stored password.
    """
    if not identifier:
        print("Error: Provide email to login.")
        return False

    if not password:
        print("Error: Password is required.")
        return False
    
    if not work_at:
        print("Error: Work at is required.")
        return False
    
    if not department:
        print("Error: Department is required.")
        return False

    session = SessionLocal()
    try:
        # Check if identifier is email or phone
        user = session.query(Employee).filter(
            (Employee.email == identifier) & (Employee.work_at == work_at) & (Employee.department == department)    
        ).first()

        if not user:
            print("Error: User not found.")
            return False

        # Verify password
        if user.password != password:
            print("Error: Incorrect password.")
            return False

        print("Login successful!")
        return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# check for the employee
def check_employee(identifier=None):
    """
    returns True if no user exist, so that we can generate a new user by calling new_user()
    """
    if not identifier:
        print("Error: Provide email or phone to login.")
        return False

    session = SessionLocal()
    try:
        # Check if identifier is email or phone
        user = session.query(Employee).filter(
            (Employee.email == identifier)
        ).first()

        if not user:
            return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# to get the department and mnc name
def get_employee_details(identifier=None):
    if not identifier:
        print("Error: Provide email to get details.")
        return None

    session = SessionLocal()
    try:
        user = session.query(Employee).filter(Employee.email == identifier).first()
        if user:
            return user.department, user.work_at
        else:
            print("Error: User not found.")
            return None

    except Exception as e:
        print(f"Error occurred: {e}")
        return None

    finally:
        session.close()


''' FOR MNC TABLE MANAGEMENT...............................................................................'''

# add new MNC
def add_MNC(name = None, pincode=None, encode=None, contact=None):
    '''
    create a new MNC in the database
    '''
    if not name:
        print("Error: No Name given")
        return None

    if not pincode:
        print("Error: No location given")
        return None

    if not contact:
        print("Error: No contact given")
        return None

    session = SessionLocal()
    try:
        mnc = MNC(name=name, pincode=pincode, encode=encode, contact=contact)
        session.add(mnc)
        session.commit()
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# add to the count
def add_count(pincode=None):
    '''
    add the count MNC in the database
    '''
    if not pincode:
        print("Error: No location given")
        return None

    session = SessionLocal()
    try:
        stmt = (
            update(MNC)
            .where(MNC.pincode == str(pincode))
            .values(count=MNC.count + 1)
        )
        result = session.execute(stmt)
        if result.rowcount == 0:
            print(f"No record found for pincode {pincode}")
            session.rollback()
            return False
        session.commit()
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# get the mnc name
def get_mnc(pincode=None):
    '''
    get MNC name from the database
    '''
    if not pincode:
        print("Error: No location given")
        return None

    session = SessionLocal()
    try:
        mnc = session.query(MNC.name).filter(
            (MNC.pincode==pincode)
        ).scalar()
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# get the encode of mnc
def get_encode(pincode=None):
    '''
    get MNC name from the database
    '''
    if not pincode:
        print("Error: No location given")
        return None

    session = SessionLocal()
    try:
        mnc = session.query(MNC.encode).filter(
            (MNC.pincode==pincode)
        ).scalar()
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# checks if encode exists
def check_encode(encode=None):
    if not encode:
        print('Error')
        return None
    
    session = SessionLocal()
    try:
        encode = session.query(MNC.encode).filter(
            (MNC.encode==encode)
        ).first()
        if encode:
            return True
        return False
    except Exception as e:
        print(e)
        return None
    finally:
        session.close()

# get the count of complaints at an MNC
def get_count(work_at=None, pincode = None):

    session = SessionLocal()
    try:
        if pincode or work_at:
            record = session.query(MNC.count).filter(
                ((MNC.name == work_at) | (MNC.pincode == pincode))
            ).first()
            return record[0] if record else None
        else:
            print('Maybe here is problem')
            print("Error: Provide MNC or pincode to check")
            return None

    except Exception as e:
        print(f'Error occurred: {e}')
        return None
    finally:
        session.close()

# nearest mnc
def nearest_mnc(pincode=None):
    '''
    will return the nearest MNC based on pincode
    '''
    if not pincode:
        print("Error: Not given pincode")
        return None

    session = SessionLocal()
    try:
        pincode = int(pincode)
        pincodes = session.query(MNC.pincode).all()
        flat_pincodes = [name[0] for name in pincodes]
        nearest = min(flat_pincodes, key=lambda x: abs(int(x) - pincode))
        return str(nearest)
    except Exception as e:
        print(f'Error: {e}')
        return None
    finally:
        session.close()

# get id of mnc
def get_mnc_id(name=None):
    '''
    get MNC id from the database
    '''
    if not name:
        print("Error: No Name given")
        return None

    session = SessionLocal()
    try:
        mnc = session.query(MNC.id).filter(
            (MNC.name==name)
        ).scalar()
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# def get mnc name from id
def get_mnc_name_from_id(mnc_id=None):
    '''
    get MNC name from the database using id
    '''
    if not mnc_id:
        print("Error: No id given")
        return None

    session = SessionLocal()
    try:
        mnc = session.query(MNC.name).filter(
            (MNC.id==mnc_id)
        ).scalar()
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# to get mnc pincode from name
def get_mnc_pincode_from_name(name=None):
    '''
    get MNC pincode from the database using name
    '''
    if not name:
        print("Error: No Name given")
        return None

    session = SessionLocal()
    try:
        mnc = session.query(MNC.pincode).filter(
            (MNC.name==name)
        ).scalar()
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()

# to get list of all mnc names and contact
def get_all_mnc_names_and_contact():
    '''
    get all MNC names and contact from the database
    '''
    session = SessionLocal()
    try:
        obj = session.query(MNC.name, MNC.contact).all()
        mnc = [(name, contact) for name, contact in obj]
        return mnc
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        session.close()


''' FOR ADMIN ACCESS'''
# to check if admin id exist
def check_admin(email=None):
    if not email:
        print("Error: Provide email login as admin.")
        return False
    
    session = SessionLocal()
    try:
        user = session.query(Admin).filter(
            (Admin.email == email)
        ).first()

        if user:
            return True
        return False
   
    except Exception as e:
        print('Error caused by Admin:',e)
        return False
    finally:
        session.close()

# to verify the admin
def verify_admin(email=None, password=None):
    if not email:
        print("Error: Provide email to login.")
        return False

    if not password:
        print("Error: Password is required.")
        return False

    session = SessionLocal()
    try:
        user = session.query(Admin).filter(
            (Admin.email == email)
        ).first()

        if not user:
            print("Error: User not found.")
            return False

        # Verify password
        if user.password != password:
            print("Error: Incorrect password.")
            return False

        print("Login successful!")
        return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# update the user and password
def change_admin(email=None, password=None):
    if not password:
        print("Error: no password")
        return
    if not email:
        print('Error: No new email')
        return 
    
    session = SessionLocal()
    try:
        admin = session.query(Admin).first()

        admin.email = email
        admin.password = password
        session.commit()
        return True

    except Exception as e:
        session.rollback()
        print("Error:",e)
        return False
    finally:
        session.close()

''' FOR COMPLAINT TABLE MANAGEMENT.........................................................................'''

# adding new complaint
def new_complaint(complaint_id,user_id, date, location_latitude=None, location_longitude=None, anonymous=None, department=None, nearby_MNC=None, resolved=False, votes=1):
    """
    Add a new complaint.
    Mandatory fields: user_id, date, location, anonymous, department, nearby_MNC
    Optional fields: category, detected_category, resolved (default True), votes (default 1)
    """
    session = SessionLocal()
    try:
        # Validate mandatory fields
        print(user_id, date, location_latitude, location_longitude, department, nearby_MNC)
        if not (user_id and date and location_latitude and location_longitude and department and nearby_MNC):
            print("Error: Missing mandatory fields.")
            return False

        complaint = Complaint(
            complaint_id = complaint_id,
            user_id=user_id,
            date=date,
            location_latitude=location_latitude,
            location_longitude=location_longitude,
            anonymous=anonymous,
            resolved=resolved,
            votes=votes,
            department=department,
            nearby_MNC=nearby_MNC
        )

        session.add(complaint)
        session.commit()
        print("Complaint added successfully!")
        return True

    except Exception as e:
        session.rollback()
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# fetch the complaints by user
def get_complaints(user_id=None, department=None, resolved=None, mnc=None):
    """
    Retrieve complaints based on filters:
    - user_id (required if provided)
    - department (optional)
    - resolved status (optional)
    """
    if not user_id and not department and resolved is None:
        return get_all_complaints()

    session = SessionLocal()
    try:
        query = session.query(Complaint)

        # Build conditions dynamically
        if user_id is not None:
            query = query.filter(Complaint.user_id == user_id)
        if department is not None:
            query = query.filter(Complaint.department == department)
        if resolved is not None:
            query = query.filter(Complaint.resolved == resolved)
        if mnc is not None:
            mnc = get_mnc_pincode_from_name(mnc)
            query = query.filter(Complaint.nearby_MNC == mnc)

        complaints = query.all()
        return complaints

    except Exception as e:
        print(f"Error occurred: {e}")
        return []

    finally:
        session.close()
        
# fetch all complaints
def get_all_complaints():
    """
    Fetch all complaints with full information.
    Returns a list of Complaint objects.
    """
    session = SessionLocal()
    try:
        complaints = session.query(Complaint).all()
        if not complaints:
            print("No complaints found.")
            return []
        return complaints
    except:
        print(f"Error occurred")
        return []
    finally:
        session.close()

# increasing the votes
def add_votes(complaint_id):
    """
    Increase the vote count of a complaint by its ID.
    """
    session = SessionLocal()
    try:
        complaint = session.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
        
        if not complaint:
            print("Error: Complaint not found.")
            return False

        complaint.votes += 1
        session.commit()
        print(f"Vote added successfully! Current votes: {complaint.votes}")
        return True

    except:
        session.rollback()
        print(f"Error occurred")
        return False

    finally:
        session.close()

# get the total number of complaints
def get_complaint_count(resolved=None, department=None, mnc=None):
    """
    Get the total number of complaints.
    Optional filters:
    - resolved: True/False to filter by resolution status
    - department: Filter by department name
    - mnc: Filter by nearby MNC name
    """
    mnc = get_mnc_pincode_from_name(mnc) if mnc else None
    session = SessionLocal()
    try:
        query = session.query(func.count(Complaint.complaint_id))

        if resolved is not None:
            query = query.filter(Complaint.resolved == resolved)
        if department is not None:
            query = query.filter(Complaint.department == department)
        if mnc is not None:
            query = query.filter(Complaint.nearby_MNC == mnc)

        total_count = query.scalar() or 0
        return total_count

    except Exception as e:
        print(f"Error occurred: {e}")
        return 0

    finally:
        session.close()    

# get the total votes
def get_total_votes():
    """
    Get the total number of votes across all complaints.
    """
    session = SessionLocal()
    try:
        total_votes = session.query(Complaint).with_entities(func.sum(Complaint.votes)).scalar() or 0
        return total_votes
    except Exception as e:
        print(f"Error occurred: {e}")
        return 0
    finally:
        session.close()

# get the complaint with highest votes
def get_top_complaint():
    """
    Get the complaint with the highest number of votes.
    Returns the Complaint object or None if no complaints exist.
    """
    session = SessionLocal()
    try:
        top_complaint = session.query(Complaint).order_by(Complaint.votes.desc()).first()
        return top_complaint.complaint_id if top_complaint else None
    except Exception as e:
        print(f"Error occurred: {e}")
        return None
    finally:
        session.close()

# to mark a complaint as resolved
def mark_resolved(complaint_id):
    """
    Mark a complaint as resolved by its ID.
    """
    session = SessionLocal()
    try:
        complaint = session.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
        
        if not complaint:
            print("Error: Complaint not found.")
            return False

        complaint.resolved = True
        session.commit()
        print(f"Complaint {complaint_id} marked as resolved.")
        return True

    except Exception as e:
        session.rollback()
        print(f"Error occurred: {e}")
        return False

    finally:
        session.close()

# to get complaints by year/month/day
def get_complaint_time(year=None, month=None, day=None):
    """
    Get the total number of complaints based on year, month, and day.
    """
    session = SessionLocal()
    try:
        query = session.query(func.count(Complaint.complaint_id))

        if year is not None:
            query = query.filter(func.extract('year', Complaint.date) == year)
        if month is not None:
            query = query.filter(func.extract('month', Complaint.date) == month)
        if day is not None:
            query = query.filter(func.extract('day', Complaint.date) == day)

        total_count = query.scalar() or 0
        return total_count

    except Exception as e:
        print(f"Error occurred: {e}")
        return 0

    finally:
        session.close()





''' FOR MONGODB COMPLAINT MANAGEMENT.......................................................................'''

# Add Complaint
def mongo_add_complaint(complaint_id, image_path=None, description=None, category=None, predicted_category=None):
    """
    Add a complaint.
    - complaint_id must be provided (custom, not auto-generated).
    - Either image_path or description must be provided (not both empty).
    - category and predicted_category must be provided lists.
    """
    if not complaint_id:
        raise ValueError("complaint_id must be provided.")

    if not image_path and not description:
        raise ValueError("Either image_path or description must be provided.")
    
    if not category or not predicted_category:
        raise ValueError("Category and predicted_category must be provided.")

    complaint = Mongo_Complaint(
        complaint_id=complaint_id,
        image_path=image_path,
        description=description,
        category=category,
        predicted_category=predicted_category
    )
    complaint.save()
    return complaint

# Get Complaints
def mongo_get_complaints(complaint_id=None):
    """
    Get all complaints or a specific complaint by ID.
    """
    if complaint_id:
        return Mongo_Complaint.objects(complaint_id=complaint_id).first()
    return Mongo_Complaint.objects()

# Get all complaints
def mongo_get_all_complaints():
    """
    Fetch all complaints from MongoDB.
    """
    return list(Mongo_Complaint.objects())


''' FOR VOTES MANAGEMENT.........................................................................................'''

# Add a vote
def add_vote_id(complaint_id, user_id):
    """
    Add a user ID to the list of voters for a specific complaint.
    """
    if not complaint_id or user_id is None:
        print("Error: complaint_id and user_id must be provided.")
        return False

    try:
        votes_record = Votes.objects(complaint_id=complaint_id).first()

        if not votes_record:
            # Create a new record if it doesn't exist
            votes_record = Votes(complaint_id=complaint_id, user_ids=[user_id])
        else:
            if user_id in votes_record.user_ids:
                print("User has already voted for this complaint.")
                return False
            votes_record.user_ids.append(user_id)

        votes_record.save()
        print("Vote recorded successfully.")
        return True

    except Exception as e:
        print(f"Error occurred: {e}")
        return False

# check users vote
def check_user_vote(complaint_id, user_id):
    """
    Check if a user has already voted for a specific complaint.
    """
    if not complaint_id or user_id is None:
        return False

    try:
        votes_record = Votes.objects(complaint_id=complaint_id).first()

        if not votes_record:
            return False  # No votes recorded for this complaint yet

        return user_id in votes_record.user_ids

    except Exception as e:
        print(f"Error occurred: {e}")
        return False
    
# get the dictionary as {complaint_id: bool for input user}
def get_votes_dict(user_id=None):
    try:
        results = {}
        docs = Votes.objects()
        if user_id:
            for doc in docs:
                results[doc.complaint_id] = user_id in doc.user_ids
        else:
            for doc in docs:
                results[doc.complaint_id] = doc.user_ids
        return results
    except Exception as e:
        print("Error: ",e)
        return {}

