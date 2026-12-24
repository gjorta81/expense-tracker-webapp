import pytest
import json
# We use a convention where the 'client' fixture provides the functional testing client instance.

@pytest.fixture
def client():
    """
    Flask's built-in TestClient fixture provides a client instance that can be used 
    to make requests to the running Flask application context.
    """
    from app import app as api_app # Correctly importing the application instance
    
    app = api_app
    app.config.update({
        "TESTING": True,
        "DEBUG": True
    })
    
    with app.test_client() as client:
        yield client

@pytest.fixture
def api_client(client):
    """
    A wrapper fixture that holds the active testing client instance.
    This is the object used to make requests.
    """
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

    # Act: Send the POST request to the expense endpoint using the client instance
    response = api_client.post('/api/expenses', 
                                 data=json.dumps(new_expense),
                                 content_type='application/json')
    
    # Assert: Check the response status code and body
    assert response.status_code == 201
    assert b"Expense recorded successfully" in response.data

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
#     assert response.status_code == 400
#     assert b"Missing one or more required fields" in response.data
