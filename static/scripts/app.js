/**
 * Expense Tracker Frontend JavaScript Logic (app.js)
 * Handles all AJAX communication between the web page and the Flask backend API.
 */

const API_BASE_URL = '/api';

// --- Utility Functions ---

/**
 * Global function to handle fetch requests and parse JSON.
 * @param {string} endpoint - The API path (e.g., '/api/expenses').
 * @param {object} [data={}] - Body data to send with POST/PUT requests.
 * @param {string} method - HTTP method (GET, POST, PUT, DELETE).
 * @returns {Promise<object>} The parsed JSON response body.
 */
async function apiFetch(endpoint, data = {}, method = 'GET') {
    const url = `${API_BASE_URL}${endpoint}`;
    
    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            },
            body: method !== 'GET' ? JSON.stringify(data) : undefined
        });

        // Attempt to parse response body. Handle successful status codes separately.
        if (response.status >= 400) {
            const errorBody = await response.text();
            // Try to parse the error body for structured feedback
            try {
                const errorJson = JSON.parse(errorBody);
                throw new Error(errorJson.error || `Server responded with status ${response.status}`);
            } catch (e) {
                throw new Error(`Server responded with status ${response.status}. Details: ${errorBody.substring(0, 100)}`);
            }
        }

        // Successful response parsing
        if (response.status === 204) { // No Content
            return null; 
        }
        return await response.json();

    } catch (error) {
        console.error("Fetch error:", error);
        // Display user-friendly error message to the user on the screen
        alert(`Error during ${method} request: ${error.message}`);
        throw error;
    }
}

// --- Specific Feature Implementations ---

/**
 * Fetches all current transactions and renders them.
 */
async function loadTransactions() {
    console.log("Fetching current transactions...");
    try {
        const expenses = await apiFetch('/expenses', {}, 'GET');
        
        const listElement = document.getElementById('transaction-list');
        if (!listElement) return;

        if (expenses && expenses.length > 0) {
            // Clear the empty state and render the list
            listElement.innerHTML = ''; 
            renderTransactionList(expenses);
        } else {
            // Handle empty state
            listElement.innerHTML = `
                <div class="text-center py-5 empty-state">
                    <span class="empty-state-icon">📄</span>
                    <p class="empty-state-text">No expenses recorded yet.</p>
                    <a href="#" class="btn btn-primary btn-small mt-3 block">Start Tracking Expenses →</a>
                </div>
            `;
        }
    } catch (e) {
        // Error already alerted by apiFetch, just log/pass
    }
}


/**
 * Adds a new expense transaction.
 * @param {object} expenseDetails - The expense data (date, amount, description, category_id).
 */
async function addExpense(expenseDetails) {
    console.log("Attempting to add expense:", expenseDetails);
    try {
        const response = await apiFetch('/expenses', expenseDetails, 'POST');
        
        if (response && response.message === "Expense recorded successfully") {
            alert(`✅ Success! Expense added: ${response.expense.description} (${response.expense.amount})`);
            // After successful addition, refresh the list to show the new item
            loadTransactions(); 
        }
    } catch (e) {
        // Error handled by apiFetch, but useful to log here.
        console.error("Failed to add expense:", e.message);
    }
}

/**
 * Placeholder function to render the list into the DOM.
 * @param {Array<object>} expenses - Array of expense objects.
 */
function renderTransactionList(expenses) {
    const listElement = document.getElementById('transaction-list');
    if (!listElement) return;
    
    // In a real app, this function would map expenses to HTML elements.
    let htmlContent = '<ul class="list-group">';
    expenses.forEach(expense => {
        // Example rendering of a single expense item
        htmlContent += `
            <li class="list-group-item d-flex justify-content-between align-items-center py-3">
                <div>
                    <div class="font-bold">${expense.description} (${expense.category_id})</div>
                    <small class="text-muted">Date: ${expense.date}</small>
                </div>
                <div class="text-right">
                    <span class="font-weight-bold text-danger">-$${expense.amount.toFixed(2)}</span>
                    <button class="delete-btn btn-danger btn-small ml-2">X</button>
                </div>
            </li>`;
    });
    htmlContent += '</ul>';
    
    listElement.innerHTML = htmlContent;

    // Attach event listeners to new delete buttons
    document.querySelectorAll('.delete-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            // Logic to delete the parent transaction item
            const expenseElement = e.target.closest('li');
            // Add confirmation dialog here before calling deleteAPI
            // deleteExpense(expenseElement.dataset.id); 
        });
    });
}

// --- Initialization and Event Binding ---

// 1. Load transactions when the page loads
document.addEventListener('DOMContentLoaded', () => {
    loadTransactions();

    // Example: Binding the "Add New Expense" button/modal submission
    // We need a form submission handler in the HTML that calls this function:
    // document.getElementById('add-expense-form').addEventListener('submit', async (e) => {
    //     e.preventDefault();
    //     const expenseData = { /* collected from form fields */ };
    //     await addExpense(expenseData);
    // });
});

// Export functions for easier debugging/testing if needed
// window.loadTransactions = loadTransactions;
// window.addExpense = addExpense;