from flask import Flask, jsonify, request, render_template, url_for
import json
import os
from datetime import datetime

# --- Configuration and Setup ---
# Define the root directory for the application to find data/templates
BASE_DIR = os.path.abspath(os.path.join(__file__, '..'))
DATA_DIR = os.path.join(BASE_DIR,'data')

# File paths
EXPENSES_FILE = os.path.join(DATA_DIR, 'expenses.json')
CATEGORIES_FILE = os.path.join(DATA_DIR, 'categories.json')
BUDGETS_FILE = os.path.join(DATA_DIR, 'budgets.json')

# Initialize Flask app
app = Flask(__name__)
# CORS setup is typically needed in production, but for development, we keep it simple
# app.config['CORS_SUPPORT'] = True 

# --- Data Persistence Helpers ---

def load_data(file_path):
    """Loads data from a JSON file. Returns empty structure if file doesn't exist."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: Data file not found at {file_path}. Returning empty structure.")
        # Return expected default structure if file is missing
        if file_path == EXPENSES_FILE:
            return []
        elif file_path == CATEGORIES_FILE:
            return {"categories": []}
        elif file_path == BUDGETS_FILE:
            return {"budgets": {}}
        return None
    except json.JSONDecodeError:
        print(f"Error decoding JSON from {file_path}. Check file integrity.")
        return None

def save_data(file_path, data):
    """Saves data to a JSON file."""
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving data to {file_path}: {e}")
        return False

# --- Routes for Web Pages (Frontend) ---

@app.route('/')
def index():
    """Renders the main dashboard page."""
    return render_template('index.html')

@app.route('/expenses')
def expenses_page():
    """Renders the dedicated expenses management page."""
    return render_template('expenses.html')

@app.route('/categories')
def categories_page():
    """Renders the category management page."""
    return render_template('categories.html')

@app.route('/budgets')
def budgets_page():
    """Renders the budget setup page."""
    return render_template('budgets.html')

@app.route('/reports')
def reports_page():
    """Renders the reports and analytics page."""
    return render_template('reports.html')

# --- API Routes (Backend Data Access) ---

# 1. Categories API
@app.route('/api/categories', methods=['GET'])
def api_get_categories():
    """GET: Retrieves all categories."""
    data = load_data(CATEGORIES_FILE)
    if data is None:
        return jsonify({"error": "Could not load categories"}), 500
    return jsonify(data)

@app.route('/api/categories', methods=['POST'])
def api_create_category():
    """POST: Adds a new category."""
    global_data = load_data(CATEGORIES_FILE)
    if global_data is None:
        return jsonify({"error": "System error: Cannot access category data."}), 500
    
    new_category = request.get_json()
    if not new_category or 'name' not in new_category or 'id' not in new_category:
        return jsonify({"error": "Missing name or ID for category."}), 400

    # Simple validation to ensure ID is unique
    existing_ids = {cat['id'] for cat in global_data['categories']}
    if new_category['id'] in existing_ids:
        return jsonify({"error": "Category ID already exists."}), 409
        
    global_data['categories'].append(new_category)
    
    if save_data(CATEGORIES_FILE, global_data):
        return jsonify({"message": "Category added successfully", "category": new_category}), 201
    else:
        return jsonify({"error": "Failed to save category."}), 500


# 2. Expenses API
@app.route('/api/expenses', methods=['GET', 'POST'])
def api_expenses():
    """Handles GET (list) and POST (add) expenses."""
    if request.method == 'GET':
        # GET: List all expenses
        data = load_data(EXPENSES_FILE)
        if data is None:
            return jsonify({"error": "Could not load expenses"}), 500
        return jsonify(data)

    elif request.method == 'POST':
        # POST: Add a new expense
        global_data = load_data(EXPENSES_FILE)
        if global_data is None:
            return jsonify({"error": "System error: Cannot access expense data."}), 500

        new_expense = request.get_json()
        
        # Basic input validation
        required_fields = ['date', 'amount', 'description', 'category_id']
        if not all(field in new_expense for field in required_fields):
            return jsonify({"error": "Missing one or more required fields (date, amount, description, category_id)."}), 400

        try:
            # Data sanitation and type conversion
            amount = float(new_expense['amount'])
            if amount <= 0:
                 return jsonify({"error": "Amount must be positive."}), 400

            # Structure the expense transaction
            expense = {
                "id": len(global_data) + 1, # Simple ID generation
                "date": new_expense['date'],
                "amount": amount,
                "description": new_expense['description'],
                "category_id": new_expense['category_id'],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            global_data.append(expense)
            
            if save_data(EXPENSES_FILE, global_data):
                return jsonify({"message": "Expense recorded successfully", "expense": expense}), 201
            else:
                return jsonify({"error": "Failed to save expense."}), 500
        
        except ValueError:
            return jsonify({"error": "Invalid amount entered."}), 400


if __name__ == '__main__':
    # When running locally for development
    app.run(debug=True)