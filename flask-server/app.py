from flask import Flask, jsonify, request
import json
import os
import math

app = Flask(__name__)

# Load data
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def get_customers_data():
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        return []

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "flask-mock-server"})

@app.route('/api/customers', methods=['GET'])
def get_customers():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    customers = get_customers_data()
    total = len(customers)
    total_pages = math.ceil(total / limit) if limit > 0 else 1

    if page < 1:
        page = 1

    if page > total_pages and total > 0:
        return jsonify({
            "data": [],
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages
        })

    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_data = customers[start_idx:end_idx]

    return jsonify({
        "data": paginated_data,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages
    })

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer_by_id(customer_id):
    customers = get_customers_data()
    for c in customers:
        if c.get("customer_id") == customer_id:
            return jsonify(c)
    return jsonify({"error": "Customer not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
