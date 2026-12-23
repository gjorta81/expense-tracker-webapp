import pytest
from flask import Flask
import json

# Assuming app.py has the app instance named 'app' and the blueprints are registered
# We set up a minimal app instance for testing.
@pytest.fixture
def client():
    app = Flask(__name__)
    # Load your app's configuration and routes here
    # For testing, we load the paths/blueprints from your main app file
    # For now, we assume app.py is structured to handle this initialization.
    # TODO: Initialize app with necessary context/data fixtures
    from expense_tracker_web_app.app import app as api_app # Adjust import based on structure
    
    app.config.update({
        "TESTING": True,
        "DEBUG": True
    })
    
    with api_app.test_client() as client:
        yield client

@pytest.fixture
def api_client():
    return client

def test_add_expense_success(api_client):
    """
    Tests if a successful POST request adds an expense and returns a success status.
    """
    new_expense = {
        "date": "2026-12-20",
        "amount": 55.50,
        "description": "Groceries for the week",
        "category_id": "FOOD"
    }
    
    # Act: Send the POST request to the expense endpoint
    response = api_client.post('/api/expenses', 
                                 data=json.dumps(new_expense),
                                 content_type='application/json')
    
    # Assert: Check the response status code and body
    assert response.status_code == 201 # Assuming 201 Created for success
    assert b"Success" in response.data

# --- Future tests will go here ---

# Example of a future test:
# def test_add_expense_validation_error(api_client):
#     """Tests validation failure when a required field (like amount) is missing."""
#     invalid_expense = {
#         "date": "2026-12-20",
#         "description": "Missing amount"
#     }
#     response = api_client.post('/api/expenses', 
#                                 data=json.dumps(invalid_expense),
#                                 content_type='application/json')
#     assert response.status_code == 400 # Bad Request
#     assert b"Amount is required" in response.data

