from flask import Blueprint, jsonify, request

from services.data import get_customers_data

bp = Blueprint("customers", __name__)


@bp.route("/customers", methods=["GET"])
def get_customers():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    if page < 1 or limit < 1:
        return jsonify({"error": "page and limit must be positive integers"}), 400

    customers = get_customers_data()
    total = len(customers)

    if (page - 1) * limit >= total and total > 0:
        return jsonify(
            {
                "data": [],
                "page": page,
                "limit": limit,
                "total": total,
            }
        )

    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_data = customers[start_idx:end_idx]

    return jsonify(
        {
            "data": paginated_data,
            "page": page,
            "limit": limit,
            "total": total,
        }
    )


@bp.route("/customers/<customer_id>", methods=["GET"])
def get_customer_by_id(customer_id):
    customers = get_customers_data()
    for c in customers:
        if c.get("customer_id") == customer_id:
            return jsonify(c)
    return jsonify({"error": "Customer not found"}), 404
