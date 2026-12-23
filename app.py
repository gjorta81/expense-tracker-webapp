#!/usr/bin/env python3
"""
Expense Tracker Web Application
- Track expenses with categories
- Monthly views and budget tracking
- CSV import support
- JSON file storage (easily migratable to database later)
"""

from flask import Flask, render_template, request, jsonify, Response
import json
import os
from datetime import datetime, timedelta
from io import StringIO
import csv
from werkzeug.utils import secure_filename
import traceback

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['DATA_DIR'] = os.path.join(os.path.dirname(__file__), 'data')

# Default categories
DEFAULT_CATEGORIES = [
    {"id": 1, "name": "Food & Dining", "icon": "🍔", "budget": 500},
    {"id": 2, "name": "Transportation", "icon": "🚗", "budget": 300},
    {"id": 3, "name": "Shopping", "icon": "🛍️", "budget": 200},
    {"id": 4, "name": "Entertainment", "icon": "🎬", "budget": 150},
    {"id": 5, "name": "Utilities", "icon": "💡", "budget": 200},
    {"id": 6, "name": "Healthcare", "icon": "🏥", "budget": 300},
    {"id": 7, "name": "Housing", "icon": "🏠", "budget": 1500},
    {"id": 8, "name": "Savings", "icon": "🐷", "budget": 500},
    {"id": 9, "name": "Other", "icon": "📝", "budget": 100},
]

def get_data_file(data_type):
    """Get the path to the data file for a given type"""
    return os.path.join(app.config['DATA_DIR'], f"{data_type}.json")

def load_json_file(filename):
    """Load data from a JSON file"""
    filepath = get_data_file(filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_json_file(filename, data):
    """Save data to a JSON file"""
    filepath = get_data_file(filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Initialize default categories on first run
def init_default_data():
    """Initialize with default categories and empty data files"""
    if not os.path.exists(app.config['DATA_DIR']):
        os.makedirs(app.config['DATA_DIR'])
    
    # Initialize categories
    save_json_file('categories', DEFAULT_CATEGORIES.copy())
    save_json_file('expenses', [])
    save_json_file('budgets', [])

# Initialize on startup
init_default_data()

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home dashboard with overview"""
    return render_template('index.html')

@app.route('/expenses')
def expenses_page():
    """Main expense tracking page"""
    return render_template('expenses.html')

@app.route('/categories')
def categories_page():
    """Category management page"""
    categories = load_json_file('categories')
    return render_template('categories.html', categories=categories)

@app.route('/budgets')
def budgets_page():
    """Budget management page"""
    categories = load_json_file('categories')
    budgets = load_json_file('budgets')
    return render_template('budgets.html', categories=categories, budgets=budgets)

@app.route('/reports')
def reports_page():
    """Reports and analytics page"""
    categories = load_json_file('categories')
    expenses = load_json_file('expenses')
    return render_template('reports.html', categories=categories, expenses=expenses)

@app.route('/import/csv', methods=['POST'])
def import_csv():
    """Import expenses from CSV file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file uploaded'}), 400
    
    try:
        csv_file = file.read().decode('utf-8')
        reader = csv.DictReader(StringIO(csv_file))
        expenses = []
        
        for row in reader:
            # Handle different CSV formats
            expense = {
                "id": len(expenses) + 1,
                "date": row.get('date', row.get('Date', datetime.now().strftime('%Y-%m-%d'))),
                "amount": float(row.get('amount', row.get('Amount', row.get('$', 0)).replace('$', ''))),
                "description": row.get('description', row.get('Description', row.get('Description', ''))),
                "category_id": row.get('category_id', row.get('Category ID', row.get('Category', row.get('category', row.get('Category', 1)))), None),
                "note": row.get('note', row.get('Note', row.get('Notes', '')))
            }
            
            # Fix category_id if not a valid integer
            cat_id = expense['category_id']
            if cat_id is None:
                expense['category_id'] = 1  # Default to first category
            elif isinstance(cat_id, str):
                try:
                    expense['category_id'] = int(cat_id)
                except ValueError:
                    expense['category_id'] = 1
            
            expenses.append(expense)
        
        load_json_file('expenses')  # Ensure other data is loaded first
        expenses_by_id = {e['id']: e for e in expenses}
        
        # Reassign IDs after all are loaded
        for i, expense in enumerate(expenses):
            expense['id'] = i + 1
        
        save_json_file('expenses', expenses)
        
        return jsonify({
            'success': True,
            'message': f'Imported {len(expenses)} expenses successfully',
            'imported_count': len(expenses)
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to import CSV: {str(e)}'}), 400

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses with optional filters"""
    categories = load_json_file('categories')
    category_ids = {c['id'] for c in categories}
    
    expenses = load_json_file('expenses')
    
    # Filter by category if provided
    cat_filter = request.args.get('category_id')
    if cat_filter:
        try:
            cat_filter = int(cat_filter)
            expenses = [e for e in expenses if e['category_id'] == cat_filter]
        except ValueError:
            pass
    
    # Filter by date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            expenses = [e for e in expenses if datetime.fromisoformat(e['date'].replace('Z', '+00:00')) >= start]
        except:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d')
            expenses = [e for e in expenses if datetime.fromisoformat(e['date'].replace('Z', '+00:00')) <= end]
        except:
            pass
    
    return jsonify({'expenses': expenses})

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all categories"""
    categories = load_json_file('categories')
    return jsonify({'categories': categories})

@app.route('/api/categories', methods=['POST'])
def add_category():
    """Add a new category"""
    data = request.get_json()
    
    categories = load_json_file('categories')
    
    if 'id' in data:
        return jsonify({'error': 'Cannot manually assign ID. Auto-generation will handle this.'}), 400
    
    new_id = max([c['id'] for c in categories]) + 1 if categories else 1
    
    new_category = {
        "id": new_id,
        "name": data.get('name', 'New Category'),
        "icon": data.get('icon', '📦'),
        "color": data.get('color', '#4285F4'),
        "budget": data.get('budget', 0)
    }
    
    categories.append(new_category)
    save_json_file('categories', categories)
    
    return jsonify({'category': new_category})

@app.route('/api/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    """Update a category"""
    data = request.get_json()
    
    categories = load_json_file('categories')
    
    for i, category in enumerate(categories):
        if category['id'] == cat_id:
            old_category = category.copy()
            if 'name' in data:
                old_category['name'] = data['name']
            if 'icon' in data:
                old_category['icon'] = data['icon']
            if 'color' in data:
                old_category['color'] = data['color']
            if 'budget' in data:
                old_category['budget'] = data['budget']
            
            categories[i] = old_category
            save_json_file('categories', categories)
            
            return jsonify({'category': old_category, 'message': 'Category updated'})
    
    return jsonify({'error': 'Category not found'}), 404

@app.route('/api/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    """Delete a category"""
    categories = load_json_file('categories')
    expenses = load_json_file('expenses')
    
    # If category is being deleted, we need to handle expenses in that category
    expenses_in_category = [e for e in expenses if e['category_id'] == cat_id]
    
    if expenses_in_category:
        # Update those expenses to use the last remaining category
        if categories:
            last_cat_id = categories[-1]['id']
            for expense in expenses_in_category:
                expense['category_id'] = last_cat_id
            save_json_file('expenses', expenses)
        else:
            return jsonify({'error': 'Cannot delete category with assigned expenses'}), 400
    
    categories = [c for c in categories if c['id'] != cat_id]
    save_json_file('categories', categories)
    
    return jsonify({'message': 'Category deleted'})

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add a new expense"""
    data = request.get_json()
    
    expenses = load_json_file('expenses')
    
    new_id = max([e['id'] for e in expenses]) + 1 if expenses else 1
    
    new_expense = {
        "id": new_id,
        "date": data.get('date', datetime.now().strftime('%Y-%m-%d')),
        "amount": data.get('amount', 0),
        "description": data.get('description', ''),
        "category_id": data.get('category_id', 1),
        "note": data.get('note', '')
    }
    
    expenses.append(new_expense)
    save_json_file('expenses', expenses)
    
    return jsonify({'expense': new_expense, 'message': 'Expense added'})

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    """Update an expense"""
    data = request.get_json()
    
    expenses = load_json_file('expenses')
    
    for i, expense in enumerate(expenses):
        if expense['id'] == expense_id:
            if 'date' in data:
                expenses[i]['date'] = data['date']
            if 'amount' in data:
                expenses[i]['amount'] = data['amount']
            if 'description' in data:
                expenses[i]['description'] = data['description']
            if 'category_id' in data:
                expenses[i]['category_id'] = data['category_id']
            if 'note' in data:
                expenses[i]['note'] = data['note']
            
            save_json_file('expenses', expenses)
            return jsonify({'expense': expenses[i]})
    
    return jsonify({'error': 'Expense not found'}), 404

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense"""
    expenses = load_json_file('expenses')
    
    expenses = [e for e in expenses if e['id'] != expense_id]
    save_json_file('expenses', expenses)
    
    return jsonify({'message': 'Expense deleted'})

@app.route('/api/expenses/export/csv', methods=['GET'])
def export_expenses_csv():
    """Export expenses to CSV"""
    expenses = load_json_file('expenses')
    
    category_map = {c['id']: c['name'] for c in load_json_file('categories')}
    
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['Date', 'Description', 'Category', 'Category Name', 'Amount'])
    
    for expense in expenses:
        cat_name = category_map.get(expense['category_id'], 'Unknown')
        writer.writerow([
            expense['date'],
            expense.get('description', ''),
            expense['category_id'],
            cat_name,
            expense['amount']
        ])
    
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=expenses.csv'})

@app.route('/api/expenses/export/json', methods=['GET'])
def export_expenses_json():
    """Export expenses to JSON"""
    expenses = load_json_file('expenses')
    return jsonify({'expenses': expenses})

@app.route('/api/budgets', methods=['GET'])
def get_budgets():
    """Get all budgets"""
    budgets = load_json_file('budgets')
    return jsonify({'budgets': budgets})

@app.route('/api/budgets', methods=['POST'])
def add_budget():
    """Add a new budget for a category"""
    data = request.get_json()
    
    if 'category_id' not in data or 'amount' not in data:
        return jsonify({'error': 'category_id and amount are required'}), 400
    
    budgets = load_json_file('budgets')
    
    existing_budget = next((b for b in budgets if b['category_id'] == data['category_id']), None)
    
    if existing_budget:
        existing_budget['amount'] = data['amount']
    else:
        new_budget = {
            "category_id": data['category_id'],
            "amount": float(data['amount']),
            "created_at": datetime.now().isoformat()
        }
        budgets.append(new_budget)
    
    save_json_file('budgets', budgets)
    
    return jsonify({'budget': existing_budget or new_budget})

@app.route('/api/budgets/<int:cat_id>', methods=['DELETE'])
def delete_budget(cat_id):
    """Delete a budget for a category"""
    budgets = load_json_file('budgets')
    
    budgets = [b for b in budgets if b['category_id'] != cat_id]
    save_json_file('budgets', budgets)
    
    return jsonify({'message': 'Budget deleted'})

@app.route('/api/backup', methods=['POST'])
def backup_data():
    """Backup all data to the uploaded folder"""
    from flask import send_file
    
    data_dir = app.config['DATA_DIR']
    
    # Create backup directory
    backup_dir = os.path.join(app.config['UPLOAD_FOLDER'], 'backups', datetime.now().strftime('%Y%m%d_%H%M'))
    os.makedirs(backup_dir, exist_ok=True)
    
    # Copy data files
    for filename in ['expenses.json', 'categories.json', 'budgets.json']:
        source = os.path.join(data_dir, filename)
        if os.path.exists(source):
            dst = os.path.join(backup_dir, filename)
            with open(source, 'r') as sf:
                with open(dst, 'w') as df:
                    df.write(sf.read())
    
    return jsonify({
        'success': True,
        'backup_dir': backup_dir,
        'message': 'Backup created successfully'
    })

@app.route('/api/restore', methods=['POST'])
def restore_data():
    """Restore data from a backup"""
    import shutil
    
    if 'backup_file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    backup_file = request.files['backup_file']
    
    backup_dir = app.config['UPLOAD_FOLDER']
    os.makedirs(backup_dir, exist_ok=True)
    
    filename = secure_filename(backup_file.filename)
    filepath = os.path.join(backup_dir, filename)
    backup_file.save(filepath)
    
    # Extract backup files
    backup_data_dir = os.path.join(backup_dir, os.path.basename(filepath))
    
    # Replace current data files with backup
    for data_type in ['expenses', 'categories', 'budgets']:
        source = os.path.join(backup_data_dir, f"{data_type}.json")
        if os.path.exists(source):
            target = os.path.join(app.config['DATA_DIR'], f"{data_type}.json")
            with open(source, 'r') as sf:
                with open(target, 'w') as tf:
                    tf.write(sf.read())
    
    return jsonify({
        'success': True,
        'message': 'Data restored successfully',
        'backup_file': filename
    })

def reset_data():
    """Reset all data to defaults"""
    os.makedirs(app.config['DATA_DIR'], exist_ok=True)
    save_json_file('categories', DEFAULT_CATEGORIES.copy())
    save_json_file('expenses', [])
    save_json_file('budgets', [])

if __name__ == '__main__':
    print("Starting Expense Tracker Web App...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)