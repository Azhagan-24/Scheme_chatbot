# (Profile update route moved below, after app and login_required are defined)
"""
Main Flask Application - Government Scheme Chatbot
Serves the AI-powered virtual assistant for finding government schemes
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, send_from_directory
from flask_cors import CORS
import os
import sys
from functools import wraps
from datetime import timedelta
import uuid
from werkzeug.utils import secure_filename

# Add src directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.append(src_dir)

# Import configuration
try:
    from config.settings import Config
    CONFIG_AVAILABLE = True
except ImportError:
    CONFIG_AVAILABLE = False
    print("Config file not found. Using default configuration.")

# Import main components
from chat_handler import chat_bp
from src.db import db


app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
CORS(app)
app.register_blueprint(chat_bp)

# Configure Flask using environment variables
if CONFIG_AVAILABLE:
    flask_config = Config.get_flask_config()
    app.config.update(flask_config)
    app.secret_key = flask_config['SECRET_KEY']
else:
    app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

# Upload configuration
UPLOAD_FOLDER = os.path.join(current_dir, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Configure session for persistence across browser restarts
app.config['SESSION_PERMANENT'] = True
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)  # 7 days

CORS(app, supports_credentials=True)
from src.db import db
# Initialize chatbot components


# Upload utility functions
def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_filename(filename):
    """Generate a unique filename to prevent conflicts"""
    name, ext = os.path.splitext(secure_filename(filename))
    unique_name = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    return unique_name

# Eligibility checking functions
def check_scheme_eligibility(age, income, occupation):
    """
    Check eligibility for government schemes based on user criteria
    """
    try:
        eligible_schemes = []
        
        # Get all collections from both databases
        collections = [
            (db.client['TN_government']['agriculture'], 'Agriculture'),
            (db.client['TN_government']['education'], 'Education'),
            (db.client['TN_government']['employment'], 'Employment'), 
            (db.client['TN_government']['housing'], 'Housing'),
            (db.client['TN_government']['medical'], 'Medical'),
            (db.client['central_government']['agriculture'], 'Agriculture'),
            (db.client['central_government']['education'], 'Education'),
            (db.client['central_government']['employment'], 'Employment'),
            (db.client['central_government']['housing'], 'Housing'),
            (db.client['central_government']['medical'], 'Medical')
        ]
        
        for collection, category in collections:
            try:
                # Query schemes with flexible eligibility matching
                query = {}
                
                # Build eligibility query
                eligibility_conditions = []
                
                # Age-based matching (flexible parsing)
                eligibility_conditions.extend([
                    {"eligibility.age": {"$regex": "All", "$options": "i"}},
                    {"eligibility.age": {"$regex": f"^{age}\\+?", "$options": "i"}},
                    {"eligibility.age": {"$regex": "\\d+-\\d+", "$options": "i"}},
                    {"eligibility.age": {"$exists": False}},
                    {"eligibility.age": {"$in": [None, ""]}}
                ])
                
                # Income-based matching (flexible parsing)
                if income < 100000:  # Low income
                    eligibility_conditions.extend([
                        {"eligibility.income_below": {"$regex": "₹[1-5]", "$options": "i"}},
                        {"eligibility.income_below": {"$regex": "BPL|Below Poverty", "$options": "i"}},
                        {"eligibility.income_below": {"$regex": "Low income", "$options": "i"}}
                    ])
                elif income < 300000:  # Medium income  
                    eligibility_conditions.extend([
                        {"eligibility.income_below": {"$regex": "₹[1-5]", "$options": "i"}},
                        {"eligibility.income_below": {"$regex": "₹3", "$options": "i"}}
                    ])
                
                # Profession-based matching
                eligibility_conditions.extend([
                    {"eligibility.profession": {"$regex": "All", "$options": "i"}},
                    {"eligibility.profession": {"$regex": occupation, "$options": "i"}},
                    {"eligibility.profession": {"$exists": False}},
                    {"eligibility.profession": {"$in": [None, ""]}}
                ])
                
                # Also check in eligibility arrays (some schemes store as arrays)
                eligibility_conditions.extend([
                    {"eligibility": {"$regex": occupation, "$options": "i"}},
                    {"eligibility": {"$regex": "All citizens", "$options": "i"}},
                    {"eligibility": {"$regex": f"{age}", "$options": "i"}}
                ])
                
                # Get schemes that match any eligibility condition
                schemes = list(collection.find(
                    {"$or": eligibility_conditions}
                ).limit(20))
                
                for scheme in schemes:
                    # Convert ObjectId to string
                    if '_id' in scheme:
                        scheme['_id'] = str(scheme['_id'])
                    scheme['category'] = category
                    eligible_schemes.append(scheme)
                    
            except Exception as e:
                print(f"Error querying {category} schemes: {e}")
                continue
        
        # Remove duplicates based on scheme name
        seen_names = set()
        unique_schemes = []
        for scheme in eligible_schemes:
            scheme_name = scheme.get('scheme_name', '')
            if scheme_name and scheme_name not in seen_names:
                seen_names.add(scheme_name)
                unique_schemes.append(scheme)
        
        return unique_schemes
        
    except Exception as e:
        print(f"Error in eligibility check: {e}")
        return []

def format_eligibility_response(eligible_schemes, age, income, occupation):
    """
    Format the eligibility response for display
    """
    try:
        scheme_count = len(eligible_schemes)
        
        if scheme_count == 0:
            return f"Based on your profile (Age: {age}, Income: ₹{income:,}, Occupation: {occupation}), I couldn't find schemes that specifically match your criteria. However, you may still be eligible for universal schemes."
        
        # Group schemes by category
        categories = {}
        for scheme in eligible_schemes[:15]:  # Limit to top 15
            category = scheme.get('category', 'General')
            if category not in categories:
                categories[category] = []
            categories[category].append(scheme)
        
        response = f"Great news! Based on your profile (Age: {age}, Income: ₹{income:,}, Occupation: {occupation}), you may be eligible for {scheme_count} government schemes:\n\n"
        
        for category, schemes in categories.items():
            response += f"**{category} Schemes ({len(schemes)}):**\n"
            for i, scheme in enumerate(schemes[:5], 1):  # Top 5 per category
                scheme_name = scheme.get('scheme_name', 'Unknown Scheme')
                benefits = scheme.get('benefits', '')
                if len(benefits) > 150:
                    benefits = benefits[:150] + '...'
                response += f"{i}. **{scheme_name}**\n   {benefits}\n\n"
        
        response += "💡 **Next Steps:**\n"
        response += "• Click on any scheme above for detailed information\n"
        response += "• Visit your local government office for application guidance\n"
        response += "• Keep your documents ready (ID, income certificate, etc.)\n"
        response += "• Some schemes may have additional criteria not listed here\n\n"
        response += "Would you like more details about any specific scheme?"
        
        return response
        
    except Exception as e:
        print(f"Error formatting response: {e}")
        return f"Found {len(eligible_schemes)} matching schemes, but there was an error formatting the response."

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Please log in to access this page.', 'info')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Authentication Routes


@app.route('/')
def index():
    """Root route - redirect to login or chat interface"""
    if 'user' in session:
        return redirect(url_for('chat_interface'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html')
        
        # Verify user credentials
        result = db.verify_user(email, password)
        if result['success']:
            # Always fetch full user details for session (all fields)
            user_doc = db.get_user_by_email(email)
            if user_doc.get('success') and user_doc['user']:
                # Ensure all expected fields exist in session['user']
                user = user_doc['user']
                for k in ['phone','age','gender','state','profession','category']:
                    if k not in user:
                        user[k] = ''
                session['user'] = user
            else:
                user = result['user']
                for k in ['phone','age','gender','state','profession','category']:
                    if k not in user:
                        user[k] = ''
                session['user'] = user
            session.permanent = True  # Make session permanent
            flash(f'Welcome back, {session["user"].get("username", "User")}!', 'success')
            # Redirect to chat interface after successful login
            next_page = request.args.get('next')
            return redirect(next_page or url_for('chat_interface'))
        else:
            flash(result['message'], 'error')
            return render_template('login.html')
    
    # If user is already logged in, redirect to chat interface
    if 'user' in session:
        return redirect(url_for('chat_interface'))
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page and user creation"""
    if request.method == 'POST':
        # Use correct field names from form
        username = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        state = request.form.get('state', '')
        profession = request.form.get('profession', '')
        age = request.form.get('age', '')
        gender = request.form.get('gender', '')
        category = request.form.get('category', '')
        terms = request.form.get('terms')

        errors = {}
        if not username or len(username) < 3:
            errors['name'] = 'Username must be at least 3 characters long.'
        if not email or '@' not in email:
            errors['email'] = 'Please enter a valid email address.'
        if not password or len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters long.'
        if password != confirm_password:
            errors['confirm_password'] = 'Passwords do not match.'
        if not terms:
            errors['terms'] = 'You must agree to the terms and conditions.'
        if not state:
            errors['state'] = 'State is required.'
        if not profession:
            errors['profession'] = 'Profession is required.'
        if not age or not age.isdigit() or int(age) < 10 or int(age) > 120:
            errors['age'] = 'Please enter a valid age (10-120).'
        if not gender:
            errors['gender'] = 'Gender is required.'
        if not category:
            errors['category'] = 'Category is required.'

        if errors:
            # Only flash the first error for each field
            for field, error in errors.items():
                flash(error, 'error')
            # Pass form data back for sticky form
            form_data = {
                'name': username,
                'email': email,
                'state': state,
                'profession': profession,
                'age': age,
                'gender': gender,
                'category': category,
                'terms': terms
            }
            return render_template('register.html', form_data=form_data)

        # Save to MongoDB (schemifybot.users)
        result = db.create_user(
            username=username,
            email=email,
            password=password,
            extra={
                'phone': request.form.get('phone', ''),
                'state': state,
                'profession': profession,
                'age': int(age),
                'gender': gender,
                'category': category
            }
        )

        if result['success']:
            # Ensure all fields are present in sticky form (for login or auto-login)
            # user_doc = db.get_user_by_email(email)
            # if user_doc.get('success'):
            #     user = user_doc['user']
            #     for k in ['phone','age','gender','state','profession','category']:
            #         if k not in user:
            #             user[k] = ''
            #     session['user'] = user
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash(result['message'], 'error')
            form_data = {
                'name': username,
                'email': email,
                'phone': request.form.get('phone', ''),
                'state': state,
                'profession': profession,
                'age': age,
                'gender': gender,
                'category': category,
                'terms': terms
            }
            return render_template('register.html', form_data=form_data)
    
    # If user is already logged in, redirect to chat interface
    if 'user' in session:
        return redirect(url_for('chat_interface'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    username = session.get('user', {}).get('username', 'User')
    session.clear()
    flash(f'Goodbye, {username}! You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - protected route"""
    return render_template('dashboard.html')

@app.route('/index')
@login_required
def chat_interface():
    """Protected chat interface - requires authentication"""
    return render_template('index.html')

# Legacy route for backward compatibility
@app.route('/home')
@login_required
def home():
    """Legacy route - redirect to chat interface"""
    return redirect(url_for('chat_interface'))

## Removed duplicate /chat route. Unified Gemini-powered /chat route is registered in chat_handler.py
        

@app.route('/check-eligibility', methods=['POST'])
def check_eligibility():
    """Handle eligibility checking"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Extract user inputs
        age = str(data.get('age', '')).strip()
        income = str(data.get('income', '')).strip()
        occupation = str(data.get('occupation', '')).strip()
        
        # Validate inputs
        if not all([age, income, occupation]):
            return jsonify({'error': 'All fields (age, income, occupation) are required'}), 400
        
        try:
            age_int = int(age)
            income_int = int(income)
            if age_int < 0 or age_int > 120:
                return jsonify({'error': 'Please enter a valid age (0-120)'}), 400
            if income_int < 0:
                return jsonify({'error': 'Please enter a valid income (0 or positive)'}), 400
        except ValueError:
            return jsonify({'error': 'Please enter valid numbers for age and income'}), 400
        
        # Check eligibility using MongoDB data
        print(f"Checking eligibility for: Age={age_int}, Income={income_int}, Occupation={occupation}")
        eligible_schemes = check_scheme_eligibility(age_int, income_int, occupation)
        
        # Format response
        if eligible_schemes:
            response = format_eligibility_response(eligible_schemes, age_int, income_int, occupation)
            schemes_data = [
                {
                    'name': scheme.get('scheme_name', 'Unknown Scheme'),
                    'category': scheme.get('category', 'General'),
                    'benefits': scheme.get('benefits', '')[:200] + '...' if len(scheme.get('benefits', '')) > 200 else scheme.get('benefits', ''),
                    'how_to_apply': scheme.get('how_to_apply', 'Contact local government office'),
                    'eligibility': scheme.get('eligibility', {})
                }
                for scheme in eligible_schemes[:10]  # Limit to top 10 results
            ]
        else:
            response = f"Based on your profile (Age: {age_int}, Income: ₹{income_int:,}, Occupation: {occupation}), I couldn't find specific schemes that match all your criteria. However, this doesn't mean you're not eligible for government benefits. I recommend:\n\n1. Visiting your local government office for personalized guidance\n2. Checking state-specific schemes that may not be in our database\n3. Exploring schemes for your specific profession or age group\n4. Looking into universal schemes that don't have strict income limits"
            schemes_data = []
        
        return jsonify({
            'response': response,
            'eligible_count': len(eligible_schemes),
            'schemes': schemes_data,
            'status': 'success'
        })
        
    except Exception as e:
        print(f"Error in eligibility check: {e}")
        return jsonify({
            'error': 'Sorry, I encountered an error checking eligibility. Please try again.',
            'status': 'error'
        }), 500

@app.route('/get-schemes', methods=['GET'])
def get_schemes():
    """Get all schemes or filter by category"""
    response = "Scheme info is currently unavailable."
    formatted_schemes = []
    return jsonify({
        'schemes': formatted_schemes,
        'count': len(formatted_schemes),
        'status': 'success',
        'response': response
    })

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    """Handle file upload"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if file was selected
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'success': False, 
                'error': f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Generate unique filename
        filename = generate_unique_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save file
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'message': 'File uploaded successfully',
            'size': os.path.getsize(filepath)
        })
        
    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to upload file. Please try again.'
        }), 500

@app.route('/uploads/<filename>')
@login_required  
def uploaded_file(filename):
    """Serve uploaded files"""
    try:
        # Security: validate filename
        if not filename or '..' in filename or '/' in filename:
            return jsonify({'error': 'Invalid filename'}), 400
            
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Check if file exists
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        
    except Exception as e:
        print(f"File serve error: {e}")
        return jsonify({'error': 'Failed to serve file'}), 500

@app.route('/favicon.ico')
def favicon():
    """Serve favicon to prevent 404 errors"""
    return '', 204  # No Content response

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Government Schemes Chatbot is running',
        'timestamp': str(os.times())
    })


@app.route('/test-chat', methods=['POST', 'GET'])
def test_chat():
    """Simple test endpoint for debugging chat issues"""
    if request.method == 'GET':
        return jsonify({
            'status': 'success',
            'message': 'Chat endpoint is reachable',
            'method': 'GET'
        })
    
    try:
        data = request.get_json() or {}
        test_message = data.get('message', 'Hello SchemifyBot!')
        
        return jsonify({
            'status': 'success',
            'echo': test_message,
            'response': f"Test successful! I received: {test_message}",
            'method': 'POST'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

# Profile update route (must be after app = Flask(...) and login_required are defined)
# API endpoint to fetch current user profile details (for modal prefill)
@app.route('/profile', methods=['GET'])
@login_required
def get_profile():
    user = session.get('user')
    if not user:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    # Remove sensitive info if any
    user = dict(user)
    user.pop('password', None)
    return jsonify({'success': True, 'user': user})

# Profile update route (must be after app = Flask(...) and login_required are defined)
@app.route('/profile', methods=['POST'])
@login_required
def update_profile():
    data = request.get_json()
    if not data or 'email' not in data:
        return jsonify({'success': False, 'message': 'Invalid data'}), 400
    email = data['email'].strip().lower()
    # Only allow update for logged-in user
    if 'user' not in session or session['user']['email'] != email:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    update_fields = {}
    allowed_fields = ['name', 'phone', 'age', 'gender', 'state', 'profession', 'category']
    for field in allowed_fields:
        if field in data:
            # Map 'name' to 'username' in DB
            if field == 'name':
                update_fields['username'] = data['name']
            else:
                update_fields[field] = data[field]
    # Convert age to int if present
    if 'age' in update_fields:
        try:
            update_fields['age'] = int(update_fields['age'])
        except Exception:
            return jsonify({'success': False, 'message': 'Invalid age'}), 400
    # Update in DB
    result = db.update_user_by_email(email, update_fields)
    if result.get('success'):
        # Update session user
        user_doc = db.get_user_by_email(email)
        if user_doc.get('success'):
            session['user'] = user_doc['user']
        return jsonify({'success': True, 'message': 'Profile updated'})
    else:
        return jsonify({'success': False, 'message': result.get('message', 'Update failed')}), 500

# Only run the app if this file is executed directly
if __name__ == '__main__':
    print("🚀 Starting Government Schemes Chatbot...")
    print("📝 Available endpoints:")
    print("   - / (Home page)")
    print("   - /chat (Chat API)")
    print("   - /check-eligibility (Eligibility checker)")
    print("   - /get-schemes (Get all schemes)")
    print("   - /health (Health check)")
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("\n💡 Type '/help' in the chat for usage instructions")
    app.run(debug=True, host='0.0.0.0', port=5000)