from flask import Blueprint, jsonify, request, session, current_app
from datetime import date
import os

# Import local modules
import database.crud as crud
import misc
from model.predict_category import predict_category
from model.similarity import department

# API blueprint - will be registered in main app.py
api = Blueprint('api', __name__)

# ---------------------
# JSON API endpoints for mobile app
# ---------------------

@api.route('/stats', methods=['GET'])
def api_stats():
    """Return overall stats: total, resolved, pending complaints and total votes."""
    try:
        total = crud.get_complaint_count()
        resolved = crud.get_complaint_count(resolved=1)
        pending = crud.get_complaint_count(resolved=0)
        votes = crud.get_total_votes()
        return jsonify({
            'total_complaints': int(total),
            'resolved_complaints': int(resolved),
            'pending_complaints': int(pending),
            'total_votes': int(votes)
        })
    except Exception as e:
        print('Error in /api/stats', e)
        return jsonify({'error': str(e)}), 500


@api.route('/top_complaint', methods=['GET'])
def api_top_complaint():
    """Return the highest voted complaint with merged SQL + Mongo details."""
    try:
        top_id = crud.get_top_complaint()
        if not top_id:
            return jsonify({'error': 'No complaints found'}), 404

        # Fetch SQL item and mongo item and merge
        sql_list = crud.get_complaints()
        sql_item = None
        for i in sql_list:
            if i.complaint_id == top_id:
                sql_item = misc.sql_list([i])[0]
                break

        mongo_item = crud.mongo_get_complaints(complaint_id=top_id)
        if not sql_item and not mongo_item:
            return jsonify({'error': 'Complaint details not found'}), 404

        merged = {}
        if sql_item:
            merged.update(sql_item)
        if mongo_item:
            # Normalize any stored image path (absolute filesystem path, relative path,
            # or stored filename) to an HTTP URL that the client can fetch.
            image_path = mongo_item.image_path
            image_url = None
            try:
                # If it's already a full URL or data URI, use as-is
                if image_path and image_path.startswith(('http://', 'https://', 'data:')):
                    image_url = image_path
                elif image_path:
                    # Extract filename and prefer the actual file that exists under static/images
                    filename = os.path.basename(image_path)
                    static_images_dir = os.path.join(current_app.static_folder, 'images')
                    candidate = os.path.join(static_images_dir, filename)
                    if not os.path.exists(candidate):
                        name, _ext = os.path.splitext(filename)
                        # try common extensions in preferred order
                        for alt in ['.jpg', '.jpeg', '.png', '.gif']:
                            alt_fn = name + alt
                            if os.path.exists(os.path.join(static_images_dir, alt_fn)):
                                filename = alt_fn
                                break
                    host = request.host_url.rstrip('/') if request and request.host_url else 'http://localhost:5000'
                    image_url = f"{host}/static/images/{filename}"
                else:
                    image_url = None
            except Exception:
                # Fallback: return whatever was stored
                image_url = image_path

            merged.update({
                'image_path': image_url,
                'description': mongo_item.description,
                'category': mongo_item.category
            })

        return jsonify({'complaint': merged})
    except Exception as e:
        print('Error in /api/top_complaint', e)
        return jsonify({'error': str(e)}), 500


@api.route('/complaints', methods=['GET'])
def api_get_complaints():
    """Return merged complaints (SQL + Mongo) with optional filtering/query params.
    Query params supported: sort_by, user (identifier), resolved (0/1)
    """
    try:
        # filtering by user identifier
        user_identifier = request.args.get('user')
        resolved_param = request.args.get('resolved')

        # default: return all
        data = misc.get_data()
        return jsonify({'complaints': data})
    except Exception as e:
        print('Error in /api/complaints', e)
        return jsonify({'error': str(e)}), 500


@api.route('/complaint/<complaint_id>', methods=['GET'])
def api_get_complaint(complaint_id):
    """Return a single complaint by id, merged SQL + Mongo."""
    try:
        sql_obj = crud.get_complaints()  # returns all, we'll search
        sql_item = None
        for i in sql_obj:
            if i.complaint_id == complaint_id:
                sql_item = misc.sql_list([i])[0]
                break

        mongo_item = crud.mongo_get_complaints(complaint_id=complaint_id)
        if not sql_item and not mongo_item:
            return jsonify({'error': 'Complaint not found'}), 404

        result = {}
        if sql_item:
            result.update(sql_item)
        if mongo_item:
            result.update({
                'image_path': mongo_item.image_path,
                'description': mongo_item.description,
                'category': mongo_item.category
            })

        return jsonify(result)
    except Exception as e:
        print('Error in /api/complaint/<id>', e)
        return jsonify({'error': str(e)}), 500


@api.route('/images', methods=['GET'])
def api_images():
    """Return list of images and related contents from MongoDB complaints."""
    try:
        mongo_all = crud.mongo_get_all_complaints()
        images = misc.mongo_list(mongo_all)
        
        # Convert all image paths to absolute URLs using the request host,
        # and prefer actual files found in static/images (try alternate extensions).
        host = request.host_url.rstrip('/') if request and request.host_url else 'http://localhost:5000'
        static_images_dir = os.path.join(current_app.static_folder, 'images')
        for img in images:
            try:
                p = img.get('image_path')
                if p and p.startswith(('http://', 'https://', 'data:')):
                    # already usable
                    continue
                if p:
                    filename = os.path.basename(p)
                    candidate = os.path.join(static_images_dir, filename)
                    if not os.path.exists(candidate):
                        name, _ext = os.path.splitext(filename)
                        for alt in ['.jpg', '.jpeg', '.png', '.gif']:
                            alt_fn = name + alt
                            if os.path.exists(os.path.join(static_images_dir, alt_fn)):
                                filename = alt_fn
                                break
                    img['image_path'] = f"{host}/static/images/{filename}"
                else:
                    img['image_path'] = None
            except Exception:
                # on error, leave value as-is
                pass
        
        return jsonify({'images': images})
    except Exception as e:
        print('Error in /api/images', e)
        return jsonify({'error': str(e)}), 500


@api.route('/complaint/<complaint_id>/upvote', methods=['POST'])
def api_upvote(complaint_id):
    """Register an upvote from the current session user for a complaint."""
    try:
        # First, try session-based auth
        user_identifier = None
        if session.get('logged_in'):
            user_identifier = session.get('user')

        # If no session, accept identifier in JSON body (for mobile clients)
        if not user_identifier:
            data = request.get_json() or {}
            user_identifier = data.get('identifier')

        if not user_identifier:
            return jsonify({'error': 'Authentication required'}), 401

        user_id = crud.get_user_id(identifier=user_identifier)
        user_id = int(user_id[0]) if user_id else None
        if user_id is None:
            return jsonify({'error': 'Invalid user'}), 400

        # check if already voted
        if crud.check_user_vote(complaint_id=complaint_id, user_id=user_id):
            return jsonify({'status': 'already_voted'}), 200

        ok1 = crud.add_votes(complaint_id=complaint_id)
        ok2 = crud.add_vote_id(complaint_id=complaint_id, user_id=user_id)
        if ok1 and ok2:
            return jsonify({'status': 'ok'}), 200
        return jsonify({'error': 'Failed to register vote'}), 500
    except Exception as e:
        print('Error in /api/complaint/<id>/upvote', e)
        return jsonify({'error': str(e)}), 500


@api.route('/complaints', methods=['POST'])
def api_create_complaint():
    """Create a complaint from client: accepts form-data or json with category, description, media(file), location (lat,lon), anonymous(optional).
    This will reuse the existing file upload flow (predict_category, misc.generate_complaint_id, crud.new_complaint, crud.mongo_add_complaint).
    """
    try:
        print("[/api/complaints] Starting complaint creation...")
        
        # accept multipart/form-data or json
        image_file = None
        description = ''
        category = ''
        location = ''
        anonymous = True

        if request.content_type and 'multipart/form-data' in request.content_type:
            print("[/api/complaints] Handling multipart/form-data request")
            # accept both 'media' and legacy 'image' keys
            image_file = request.files.get('media') or request.files.get('image')
            description = request.form.get('description', '').strip()  # default to empty string
            category = request.form.get('category', '').strip()
            location = request.form.get('location', '').strip()
            anonymous = request.form.get('anonymous') == 'true' or request.form.get('anonymous') == 'on'
            print(f"[/api/complaints] Form data received - category: {category}, desc_len: {len(description)}, location: {location}, has_image: {bool(image_file)}")
        else:
            print("[/api/complaints] Handling JSON request")
            data = request.get_json() or {}
            # JSON clients may send a base64 image under 'media_base64' or 'image_base64'
            description = str(data.get('description', '')).strip()
            category = str(data.get('category', '')).strip()
            location = str(data.get('location', '')).strip()
            anonymous = data.get('anonymous', False)
            base64_img = data.get('media_base64') or data.get('image_base64')
            if base64_img:
                # decode and create a temporary file-like object
                import base64, io
                try:
                    header, b64 = (base64_img.split(',', 1) + [base64_img])[:2]
                except Exception:
                    b64 = base64_img
                try:
                    img_bytes = base64.b64decode(b64)
                    # create a temporary filename
                    tmp_name = f"{misc.generate_complaint_id(pincode='TMP')}.jpg"
                    tmp_path = os.path.join(current_app.config["UPLOAD_FOLDER"], tmp_name)
                    with open(tmp_path, 'wb') as f:
                        f.write(img_bytes)
                    # wrap as a simple object with filename attribute for downstream code
                    class _TmpFile:
                        def __init__(self, path, filename):
                            self.filename = filename
                            self._path = path
                        def save(self, dest):
                            import shutil
                            shutil.copyfile(self._path, dest)
                    image_file = _TmpFile(tmp_path, tmp_name)
                    print(f"[/api/complaints] Decoded base64 image to {tmp_path}")
                except Exception as e:
                    print(f"[/api/complaints] Failed to decode base64 image: {e}")

        if not category:
            return jsonify({'error': 'Category is required'}), 400

        # Parse and validate location
        try:
            if not location:
                raise ValueError("Location is required")
            lat_str, lon_str = location.split(',')
            location_latitude = float(lat_str)
            location_longitude = float(lon_str)
            if not (-90 <= location_latitude <= 90) or not (-180 <= location_longitude <= 180):
                raise ValueError(f"Invalid coordinates: {location_latitude}, {location_longitude}")
            print(f"[/api/complaints] Valid coordinates parsed: {location_latitude}, {location_longitude}")
        except Exception as e:
            print(f"[/api/complaints] Location parse error: {e}")
            return jsonify({'error': 'Invalid location format. Please ensure GPS coordinates are valid.'}), 400

        # Get pincode from coordinates
        print("[/api/complaints] Looking up pincode from coordinates...")
        pincode = misc.get_pincode_from_latlon(lat=location_latitude, lon=location_longitude)
        if not pincode:
            print("[/api/complaints] Failed to determine pincode from coordinates")
            return jsonify({'error': 'Could not determine your location. Please check if you are within city limits or try again from an open area.'}), 400
        print(f"[/api/complaints] Found pincode: {pincode}")

        # Find nearest MNC and generate complaint ID
        print(f"[/api/complaints] Finding nearest MNC for pincode {pincode}...")
        nearby_mnc = crud.nearest_mnc(pincode=pincode)
        if not nearby_mnc:
            print("[/api/complaints] No MNC found, using pincode as fallback")
            nearby_mnc = str(pincode)
        print(f"[/api/complaints] Using MNC: {nearby_mnc}")
        
        complaint_id = misc.generate_complaint_id(pincode=nearby_mnc)
        if not complaint_id:
            print("[/api/complaints] Failed to generate complaint ID")
            return jsonify({'error': 'Could not generate complaint ID'}), 500
        print(f"[/api/complaints] Generated complaint ID: {complaint_id}")

        # Handle image upload if present
        image_path = None
        if image_file and image_file.filename:
            try:
                print("[/api/complaints] Processing uploaded image...")
                ext = os.path.splitext(image_file.filename)[1].lower() or '.jpg'
                if ext not in ['.jpg', '.jpeg', '.png', '.gif']:
                    ext = '.jpg'
                image_file.filename = f'{complaint_id}{ext}'
                # Access UPLOAD_FOLDER from app config
                image_path = os.path.join(current_app.config["UPLOAD_FOLDER"], image_file.filename)
                image_file.save(image_path)
                print(f"[/api/complaints] Saved image to {image_path}")
            except Exception as e:
                print(f"[/api/complaints] Image save error: {e}")
                return jsonify({'error': 'Failed to save uploaded image'}), 500

        # Run category prediction if we have an image
        pred_category = []  # initialize as empty list
        if image_path:
            try:
                print("[/api/complaints] Running category prediction on image...")
                pred_result = predict_category(os.path.join(current_app.config["UPLOAD_FOLDER"], image_file.filename))
                if pred_result:
                    pred_category = pred_result if isinstance(pred_result, list) else [pred_result]
                print(f"[/api/complaints] Predicted categories: {pred_category}")
            except Exception as e:
                print(f"[/api/complaints] Category prediction error: {e}")
                # continue with empty predictions

        # Determine department
        print(f"[/api/complaints] Computing department for category={category}")
        try:
            # Ensure we have valid strings for department computation
            category = str(category or '').strip()
            description = str(description or '').strip()
            dept_map = department(category=category, pred_cat=pred_category or [], description=description)
            dept = dept_map[list(dept_map.keys())[0]] if dept_map else 'Main Office'
            print(f"[/api/complaints] Assigned to department: {dept}")
        except Exception as e:
            print(f"[/api/complaints] Department assignment error: {e}")
            dept = 'Main Office'  # safe fallback

        # Handle user identity
        user_id = None
        if session.get('logged_in'):
            uid = crud.get_user_id(identifier=session.get('user'))
            if uid and len(uid) > 0:
                try:
                    user_id = int(uid[0])
                    print(f"[/api/complaints] Found user_id: {user_id}")
                except (ValueError, TypeError) as e:
                    print(f"[/api/complaints] User ID parse error: {e}")

        # Create the complaint record
        today = date.today().strftime("%Y-%m-%d")
        print(f"[/api/complaints] Creating new complaint record...")

        try:
            ok = crud.new_complaint(
                complaint_id=complaint_id,
                user_id=user_id,
                date=today,
                location_latitude=location_latitude,
                location_longitude=location_longitude,
                anonymous=anonymous,
                resolved=False,
                votes=1,
                nearby_MNC=nearby_mnc,
                department=dept
            )
            if not ok:
                raise Exception("new_complaint returned False")
            print("[/api/complaints] Successfully created complaint record")
        except Exception as e:
            print(f"[/api/complaints] Failed to create complaint: {e}")
            return jsonify({'error': 'Database error while creating complaint'}), 500

        # Save media data to MongoDB
        try:
            print("[/api/complaints] Saving to MongoDB...")
            crud.mongo_add_complaint(
                complaint_id=complaint_id,
                image_path=image_path,
                description=description,
                category=category,
                predicted_category=pred_category
            )
            print("[/api/complaints] MongoDB save successful")
        except Exception as e:
            print(f"[/api/complaints] MongoDB error: {e}")
            return jsonify({'error': 'Database error while saving media data'}), 500

        # Update counters and votes
        try:
            print("[/api/complaints] Updating counts and votes...")
            crud.add_count(pincode=nearby_mnc)
            if user_id is not None:
                crud.add_vote_id(complaint_id=complaint_id, user_id=user_id)
            print("[/api/complaints] Successfully updated counts and votes")
        except Exception as e:
            print(f"[/api/complaints] Count/vote update error: {e}")
            # Non-fatal, continue

        print(f"[/api/complaints] Complaint creation successful: {complaint_id}")
        return jsonify({
            'status': 'ok',
            'complaint_id': complaint_id,
            'success': True  # for backwards compatibility
        }), 201

    except Exception as e:
        print(f"[/api/complaints] Unhandled error: {e}")
        return jsonify({'error': str(e)}), 500


@api.route('/locations', methods=['GET'])
def api_locations():
    """Return list of locations (lat/lon, votes, resolved, label) for map view."""
    try:
        points = misc.get_view()
        return jsonify({'locations': points})
    except Exception as e:
        print('Error in /api/locations', e)
        return jsonify({'error': str(e)}), 500


@api.route('/ping', methods=['GET'])
def api_ping():
    """Lightweight endpoint to test connectivity from clients."""
    return jsonify({'status': 'ok'}), 200


@api.route('/login', methods=['POST'])
def api_login():
    """API endpoint for login from mobile/JS clients. Accepts JSON: { login_input, password, user, mnc, department }
    On success sets session['logged_in']=True and session['user']=login_input and returns user info.
    """
    try:
        data = request.get_json() or {}
        login_input = data.get('loginInput') or data.get('login_input') or data.get('identifier')
        password = data.get('password')
        user = data.get('user') or data.get('userType') or 'citizen'

        if not login_input or not password:
            return jsonify({'error': 'Missing credentials'}), 400

        if user == 'citizen':
            session['role'] = 'citizen'
            if crud.verify_user(identifier=login_input, password=password):
                session['user'] = login_input
                session['logged_in'] = True
                user_id = crud.get_user_id(identifier=login_input)
                session['votes'] = crud.get_votes_dict(user_id=user_id)
                return jsonify({'success': True, 'user': {'id': user_id and user_id[0], 'name': login_input}}), 200
            else:
                return jsonify({'error': 'Invalid credentials'}), 401

        elif user == 'employee':
            session['role'] = 'employee'
            mnc_name = data.get('mnc') or data.get('mnc_name')
            department = data.get('department')
            work_at = crud.get_mnc_id(mnc_name) if mnc_name else None
            if work_at is None and mnc_name:
                # fallback: allow passing numeric id
                try:
                    work_at = int(mnc_name)
                except Exception:
                    work_at = None
            session['mnc'] = mnc_name
            session['dept'] = department
            if crud.verify_employee(identifier=login_input, password=password, work_at=work_at, department=department):
                session['user'] = login_input
                session['logged_in'] = True
                return jsonify({'success': True, 'user': {'id': login_input, 'name': login_input}}), 200
            else:
                return jsonify({'error': 'Invalid employee credentials'}), 401

        elif user == 'admin':
            session['role'] = 'admin'
            if crud.verify_admin(email=login_input, password=password):
                session['user'] = login_input
                session['logged_in'] = True
                return jsonify({'success': True, 'user': {'id': login_input, 'name': login_input}}), 200
            return jsonify({'error': 'Invalid admin credentials'}), 401

        return jsonify({'error': 'Unknown user type'}), 400
    except Exception as e:
        print('Error in /api/login', e)
        return jsonify({'error': str(e)}), 500