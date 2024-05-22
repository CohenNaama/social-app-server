from ..logging_config import logger
from flask import request, jsonify
from flask_jwt_extended import  get_jwt_identity


def paginate_query(query, model, endpoint, starting_point=0, limit=5):
    try:
        user = get_jwt_identity()

        per_page = limit

        sort_field = request.args.get('sort_field', 'Id')
        sort_order = request.args.get('sort_order', 'asc')
        sort_order = sort_order.lower()

        sort_column = getattr(query.column_descriptions[0]['entity'], sort_field, None)
        if sort_column:
            query = query.order_by(sort_column.asc() if sort_order == 'asc' else sort_column.desc())
        else:
            raise ValueError(f"Invalid sort field: {sort_field}")

        filter_field = request.args.get('filter_field', None)
        filter_value = request.args.get('filter_value', None)
        if filter_field and filter_value:
            filter_column = getattr(query.column_descriptions[0]['entity'], filter_field, None)
            if filter_column:
                query = query.filter(filter_column == filter_value)

        paginated_query = query.offset(starting_point).limit(per_page)
        items_data = [item.to_dict(user) for item in paginated_query.all()]

        response = {
            "status": "success",
            f"{endpoint}_items": items_data,
            "total_pages": (query.count() + per_page - 1) // per_page,
            "current_page": starting_point // per_page + 1,
            f"total_{endpoint}_items": query.count()
        }

        response = jsonify(response)
        return response, 200

    except Exception as e:
        msg = f"Failed to retrieve {endpoint}! \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

