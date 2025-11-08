from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response, jsonify
from flask_session import Session
from database.connect import Base, engine, init_db
from datetime import date
from dashboard import total_complaints, resolved_complaints, time_complaints
import misc
import database.crud as crud
import os

# Import ML functions needed by website (not API)
from model.predict_category import predict_category
from model.similarity import department

app = Flask(__name__)
app.secret_key = 'abcdefgh'

app.config["SESSION_TYPE"] = "filesystem"  # store sessions on disk
app.config["SESSION_FILE_DIR"] = "./flask_session_files"  # optional folder
Session(app)

# Import and register the API blueprint
from api_routes import api
app.register_blueprint(api, url_prefix='/api')

# for sql initialization
Base.metadata.create_all(bind=engine)
# for mongo initialization
init_db()

# for image storing path
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, 'static', 'images')
app.config["RESOLVED_FOLDER"] = os.path.join(app.root_path, "static", "resolved")
os.makedirs(app.config["RESOLVED_FOLDER"], exist_ok=True)
# Ensure upload folder exists for API and web uploads
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


'''
session storage
1. logged_in: bool
2. user: email or phone
3. role: citizen or employee
4. votes: 
{
    complaint_id : bool
}
'''


def nocache(view):
    """Decorator to prevent caching."""
    def no_cache(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return no_cache

# done ✅
@app.route('/')
def index():
    if 'role' not in session:
        session['role'] = 'citizen'
    return redirect(url_for('home'))


@app.route('/home')
def home():
    total_count = total_complaints()
    resolved_count = resolved_complaints()
    total_votes = crud.get_total_votes()
    highest_voted_complaint = crud.get_top_complaint()
    all_mncs = crud.get_all_mnc_names_and_contact()

    return render_template('home.html', total_count=total_count, resolved_count=resolved_count,highest_voted_complaint=highest_voted_complaint ,total_votes=total_votes, all_mncs=all_mncs)

# done ✅
@app.route("/api/complaints-data", methods=["GET"])
def complaints_data():
    try:
        year = request.args.get("year", default=None, type=int)
        month = request.args.get("month", default=None, type=int)
        labels, counts = time_complaints(year=year, month=month)

        return jsonify({"labels": labels, "values": counts})

    except Exception as e:
        import traceback
        print(">>> ERROR:", e)
        traceback.print_exc()   # full stack trace in console
        return jsonify({"error": str(e)}), 400

# done ✅
@app.route('/login', methods=['GET','POST'])
def login():
    mncs = [i[0] for i in crud.get_all_mnc_names_and_contact()]

    if request.method == 'POST':
        # Get form values
        login_input = request.form.get("login-input")   # email or phone
        password = request.form.get("password")
        user = request.form.get('user')

        # checking the credentials
        if user == 'citizen':
            session['role'] = 'citizen'
            if crud.verify_user(identifier=login_input, password=password):
                session['user'] = login_input  # store user in session
                session['logged_in'] = True

                user_id = crud.get_user_id(identifier=login_input)
                session['votes'] = crud.get_votes_dict(user_id=user_id)

                flash("Login successful!", "success")
                return redirect(url_for('profile', username=login_input))  # redirect to profile after login
        
        elif user == 'employee':
            session['role'] = 'employee'
            work_at = crud.get_mnc_id(request.form.get('mnc-name'))
            department = request.form.get('department')
            session['mnc'] = request.form.get('mnc-name')
            session['dept'] = department
            if crud.verify_employee(identifier=login_input, password=password, work_at=work_at, department=department):
                session['user'] = login_input
                session['logged_in'] = True
                flash("Login successful!", "success")
                return redirect(url_for('profile', username=login_input))
        elif user == 'admin':
            session['role'] = 'admin'
            work_at = request.form.get('mnc-name')
            department = request.form.get('department')
            if crud.verify_admin(email=login_input, password=password) and work_at=='Admin' and department=='Admin':
                session['user'] = login_input
                session['logged_in'] = True
                flash("Login successful!", "success")
                return redirect(url_for('profile', username=login_input))
        else:
            flash("Invalid credentials. Please try again.", "danger")

    return render_template('login.html', hide_file_button=True, mnc=mncs)

# done ✅
@app.route('/sign_up', methods=['GET','POST'])
def sign_up():
    if request.method == 'POST':
        signup_input = request.form.get("signup-input")  # email or phone
        password = request.form.get("password")
        confirm_password = request.form.get("confirm-password")

        # Validation: confirm password
        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return render_template("sign_up.html", hide_file_button=True)

        # if we already have the user
        if crud.check_user(identifier=signup_input):
            # Add the user to database
            if '@' in signup_input:
                crud.new_user(email=signup_input, password=password)
            else:
                crud.new_user(phone=signup_input, password=password)
            # Success case
            flash("Account created successfully!", "success")
            session['role'] = 'citizen'
            session['logged_in'] = True
            session['user'] = signup_input
            return redirect(url_for('profile', username=signup_input))
        else:
            flash("User already exists!", "warning")

    return render_template('sign_up.html', hide_file_button=True)

# done ✅
@app.route('/about')
def about():
    return render_template('about.html')

# done ✅
@app.route('/profile/<username>', methods=['GET','POST'])
def profile(username):
    # check for log in
    if not session.get('logged_in'):
        flash("Please login first!")
        return redirect(url_for('login'))
    
    # check for the username
    if session.get('user') != username:
        flash("You can only access your own profile!")
        return redirect(url_for('profile', username=session.get('user')))
    
    # check for the citizen
    if session.get('role') == 'citizen':
        if not crud.check_user(identifier=username):
            print(username, crud.get_user_id(username)[0])
            not_resolved = misc.sql_list(crud.get_complaints(user_id=crud.get_user_id(username)[0], resolved=0))
            resolved = misc.sql_list(crud.get_complaints(user_id=crud.get_user_id(username)[0], resolved=1))
            return render_template('profile.html', are_complaints = len(not_resolved), are_resolved_complaints = len(resolved), no_resolved=not_resolved, resolved_complaints = resolved)
        
    # check for the admin
    if session.get('role') == 'admin':
        if request.method == 'POST':
            # Check which button was clicked
            if 'mnc' in request.form:
                # Handle "Add New Municipal Corporation"
                return redirect(url_for('admin_add', todo='mnc'))   # or render another template

            if 'emp' in request.form:
                # Handle "Add New Employee"
                mncs = crud.get_all_mnc_names_and_contact()
                print('This is MNC',mncs)
                return render_template('admin_add.html', todo='emp', mnc=mncs)

            if 'chng' in request.form:
                return redirect(url_for('admin_add', todo='chng'))
    
    # check for the employee
    if session.get('role') == 'employee':
        dept, mnc = crud.get_employee_details(identifier=username)
        mnc = crud.get_mnc_name_from_id(mnc)
        
        if not dept or not mnc:
            flash("Employee details not found. Please contact admin.", "warning")
            return redirect(url_for('log_out'))
        
        total_complaints = crud.get_complaint_count(mnc=mnc)
        total_resolved = crud.get_complaint_count(mnc=mnc, resolved=1)
        
        not_resolved = misc.sql_list(crud.get_complaints(mnc=mnc,department=dept, resolved=0))
        resolved = misc.sql_list(crud.get_complaints(mnc=mnc,department=dept,resolved=1))

        if request.method == 'POST':
            complaint_id = request.form.get('complaint_id')
            file = request.files.get('resolved_image')

            if complaint_id and file:
                # Save file
                filename  = f"{complaint_id}.jpg"
                save_path = os.path.join(app.config["RESOLVED_FOLDER"],filename)
                file.save(save_path)

                # Mark resolved
                crud.mark_resolved(complaint_id=complaint_id)
                flash(f"Complaint {complaint_id} marked as resolved ✅")
            else:
                flash("Error: Missing complaint ID or file ⚠️")

            return render_template('profile.html', username=username, are_complaints = len(not_resolved), are_resolved_complaints = len(resolved), no_resolved=not_resolved, resolved_complaints = resolved, dept=dept, mnc=mnc, total_complaints=total_complaints, total_resolved=total_resolved)


        return render_template('profile.html', username=username, are_complaints = len(not_resolved), are_resolved_complaints = len(resolved), no_resolved=not_resolved, resolved_complaints = resolved, dept=dept, mnc=mnc, total_complaints=total_complaints, total_resolved=total_resolved)

    # default template rendering
    return render_template('profile.html', username=username)

@app.route('/admin_add/<todo>', methods=['GET','POST'])
def admin_add(todo):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('login'))

    if todo == 'mnc':
        if request.method == 'POST':
            mnc_name = request.form.get('mnc_name')
            mnc_pincode = request.form.get('mnc_pincode')
            mnc_contact = request.form.get('mnc_contact')

            if mnc_name and mnc_contact and mnc_pincode:
                encode = misc.create_encode(mnc_name)
                crud.add_MNC(name=mnc_name, pincode=mnc_pincode, contact=mnc_contact, encode=encode.upper())
                return redirect(url_for('profile', username=session['user']))
            else:
                flash('Incomplete Data', 'danger')
                return redirect(url_for('admin_add', todo=todo))
        return render_template('admin_add.html', todo=todo)
            
    elif todo == 'emp':
        if request.method == 'POST':
            emp_email = request.form.get('emp_email')
            emp_password = request.form.get('emp_password')
            work_at = request.form.get('work_at')
            department = request.form.get('department')

            if emp_email and emp_password and work_at and department:
                work_at = crud.get_mnc_id(name=work_at)
                crud.new_employee(email=emp_email, password=emp_password, work_at=work_at, department=department)
                return redirect(url_for('profile', username=session['user']))
            else:
                flash('Incomplete Data', 'danger')
                return redirect(url_for('admin_add', todo=todo))
        return render_template('admin_add.html', todo=todo)

    elif todo == 'chng':
        if request.method == 'POST':
            username = request.form.get('username')
            old = request.form.get('old_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')

            if crud.verify_admin(email=username,password=old):
                if new == confirm:
                    crud.change_admin(email=username, password=new)
                    return redirect(url_for('profile', username=session['user']))
                else:
                    flash('Password doesnt match', 'danger')
                    return redirect(url_for('admin_add', todo=todo))
            else:
                flash('Invalid Access','danger')
                return redirect(url_for('log_out'))
        return render_template('admin_add.html', todo=todo)

    return render_template("admin_add.html", todo=todo)

# @app.route('/api/admin_graph', method=['GET'])
# def admin_graph():
#     try:
#         year = request.args.get("year", default=None, type=int)
#         month = request.args.get("month", default=None, type=int)
#         labels, counts = time_complaints(year=year, month=month)

#         return jsonify({"labels": labels, "values": counts})
#     except Exception as e:
#         print('Error at admin_graph', e)
#         return jsonify({"error": str(e)}), 400

# done ✅
@app.route('/map_view')
def map_view():
    points = misc.get_view()
    # print(points)
    return render_template('map_view.html', points=points)

# done ✅
@app.route('/complaints', methods=['GET', 'POST'])
def complaints():

    sort_by = request.args.get("sort_by")

    total_complaints = misc.get_data()
    if sort_by == "latest":
        total_complaints = misc.sort_complaints_by_date(complaints=total_complaints, ascending=False)
    elif sort_by == "oldest":
        total_complaints = misc.sort_complaints_by_date(complaints=total_complaints)
    elif sort_by == "resolved":
        total_complaints = misc.sort_complaints_by_resolved(complaints=total_complaints)
    elif sort_by == "unresolved":
        total_complaints = misc.sort_complaints_by_resolved(complaints=total_complaints, resolved_first=False)
    elif sort_by == "location-near":
       pass
    elif sort_by == "location-far":
        pass
    elif sort_by == 'alpha-z':
        total_complaints = misc.sort_complaints_by_id(complaints=total_complaints,ascending=True)
    elif sort_by == 'alpha-a':
        total_complaints = misc.sort_complaints_by_id(complaints=total_complaints, ascending=False)
    else:
        total_complaints = total_complaints


    user_id = crud.get_user_id(identifier=session['user'])
    if user_id:
        session['votes'] = crud.get_votes_dict(user_id=int(user_id[0]))
        has_upvoted = session['votes']
    else:
        has_upvoted = True

    if session.get('role') == 'citizen':
        if session.get('logged_in'):
            user_id_data = crud.get_user_id(session['user'])[0]
            if user_id_data is not None:
                user_id = int(user_id_data)
            if request.method == 'POST':
                complaint_id = request.args.get('item_id')
                has_upvoted = crud.check_user_vote(complaint_id=complaint_id, user_id=user_id)
                if complaint_id:
                    if has_upvoted:
                        flash("You already voted for this complaint!")
                    else:
                        crud.add_votes(complaint_id=complaint_id)
                        crud.add_vote_id(complaint_id=complaint_id, user_id=user_id)
                        flash("Your vote has been recorded. Thank you!")
                return redirect(url_for('complaints', has_upvoted=has_upvoted))
            # else:
            #     flash("Please log in to vote on complaints.", "warning")
            #     return redirect(url_for('login'))

    return render_template('complaints.html', total_complaints=total_complaints, has_upvoted=has_upvoted)

# done ✅
@app.route('/file_complaint', methods=['GET','POST'])
def file_complaint():
    today = date.today().strftime("%Y-%m-%d")
    if request.method == 'POST':
        clicked_button = request.form.get('action')
        if clicked_button == 'back':
            return render_template('file_complaint.html', hide_file_button=True, cur_date=today)
        
        if clicked_button == 'save':
                
            # Get the form inputs
            image_file = request.files.get('image')  # Returns FileStorage object
            description = request.form.get('description')
            category = request.form.get('category')
            location = request.form.get('location')
            # date_val = request.form.get('date')
            anonymous = request.form.get('anonymous') == 'on'  # checkbox returns 'on' if checked

            if not (image_file or description):
                print('No complaint info given')
                return render_template('file_complaint.html', hide_file_button=True, cur_date=today)

            # handle the location
            location = location.split(',')
            try:
                location_latitude, location_longitude = float(location[0]), float(location[1])
                print(location_latitude, location_longitude)
                pincode = misc.get_pincode_from_latlon(lat=location_latitude, lon=location_longitude)
                print(pincode)
                if not pincode:
                    return render_template('file_complaint.html', hide_file_button=True, cur_date=today, error="Invalid location")
            except Exception as e:
                print(f"Error fetching pincode: {e}")
                return render_template('file_complaint.html', hide_file_button=True, cur_date=today, error="Invalid location format")


            # nearby mnc
            nearby_mnc = crud.nearest_mnc(pincode=pincode)

            # generate the complaint id (by finding encode of nearest MNC thorugh pincode)
            complaint_id = misc.generate_complaint_id(pincode=nearby_mnc)

            # Generate image name and handle image saving
            image_path = None
            try:
                if image_file and image_file.filename != "": 
                    ext = os.path.splitext(image_file.filename)[1]   
                    image_file.filename = f'{complaint_id}{ext}'
                    image_path = os.path.join(app.config["UPLOAD_FOLDER"], image_file.filename)
                    image_file.save(image_path)
            except Exception as e:
                print(f"Error saving file: {e}")
                return render_template('file_complaint.html', hide_file_button=True, cur_date=today, error="Failed to save image")
            


            # handling the predicted class
            pred_category = predict_category(os.path.join(app.config["UPLOAD_FOLDER"], image_file.filename))

            # department
            val = department(category=category, pred_cat=pred_category,description=description)
            dept = val[list(val.keys())[0]] if val else 'Main Office'

            # user id
            user_id = crud.get_user_id(session['user'])[0]
            user_id = int(user_id) if user_id else None

            try:
                # SQL saving
                crud.new_complaint(
                    complaint_id=complaint_id, 
                    user_id=user_id, 
                    date=today, 
                    location_latitude=location_latitude, 
                    location_longitude=location_longitude, 
                    anonymous=anonymous, 
                    resolved=False,
                    votes = 1,
                    nearby_MNC=nearby_mnc, 
                    department=dept
                    )
                # mongo saving
                crud.mongo_add_complaint(
                    complaint_id=complaint_id, 
                    image_path=image_path, 
                    description=description, 
                    category=category, 
                    predicted_category=pred_category
                )
                crud.add_count(pincode=nearby_mnc)  # increment the complaint count for that MNC
                crud.add_vote_id(complaint_id=complaint_id, user_id=user_id)  # add initial vote from the user

                return redirect(url_for('profile', username=session['user']))

            except Exception as e:
                print(f"Error saving complaint in Database: {e}")
                return render_template('file_complaint.html', hide_file_button=True, cur_date=today, error="Database error")

    return render_template('file_complaint.html', hide_file_button=True, cur_date=today)

# done ✅
@app.route('/out')
def log_out():
    session['logged_in'] = False
    session['role'] = 'citizen' 
    session['user'] = None
    session['votes'] = {}
    return redirect(url_for('home'))

@app.route("/dashboard")
@nocache
def dashboard():
    if not session.get("logged_in"):
        flash("Please login first!")
        return redirect(url_for("login"))
    return f"Hello {session.get('username')}! Welcome to your dashboard."



# ---------------------
# Note: All API routes have been moved to api_routes.py
# ---------------------


if __name__ == '__main__':
    # Bind to 0.0.0.0 so the server is reachable from other devices on the LAN.
    # Keep debug and reloader off for predictable behavior when launched from scripts.
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
    # app.run(debug=True)