from flask import Blueprint, jsonify, request
import os
from utils.json_schema import (login_required, response_schema)
from app.models.v2 import Review, Response
from app import create_app, db
from cerberus import Validator

# create a version 2 blueprint for owner responses
response = Blueprint('responses', __name__)

# create application istance and push it to app context
app = create_app(os.getenv('APP_SETTINGS'))
app.app_context().push()


@response.route('businesses/reviews/<reviewId>/response', methods=['POST'])
@login_required
def create_response(current_user, reviewId):
    """Add an owner response to a review. Only the business owner can respond."""
    review = Review.query.filter_by(id=reviewId).first()
    if not review:
        return jsonify({"message": "Review not found"}), 401
    if review.rvwbusines.bsowner.id != current_user.id:
        return jsonify({"Error": "Sorry!, You can only respond to reviews on your own business"}), 401
    if review.response is not None:
        return jsonify({"Error": "This review already has a response. Edit it instead."}), 401
    data = request.get_json()
    validator = Validator(response_schema)
    validator.validate(data)
    errors = validator.errors
    if errors:
        return jsonify({"Errors": errors}), 401
    new_response = Response(body=data['body'], review_id=review.id, user_id=current_user.id)
    db.session.add(new_response)
    db.session.commit()
    return jsonify({
        "message": "Response added",
        "Response": {'id': new_response.id, 'body': new_response.body,
                     'review_id': new_response.review_id, 'user_id': new_response.user_id
                     }}), 201


@response.route('businesses/reviews/<reviewId>/response', methods=['PUT'])
@login_required
def update_response(current_user, reviewId):
    """Edit an existing response. Only the response owner can edit."""
    review = Review.query.filter_by(id=reviewId).first()
    if not review or review.response is None:
        return jsonify({"message": "Response not found"}), 401
    if review.response.user_id != current_user.id:
        return jsonify({"Error": "You can only edit your own response"}), 401
    data = request.get_json()
    validator = Validator(response_schema)
    validator.validate(data)
    errors = validator.errors
    if errors:
        return jsonify({"Errors": errors}), 401
    review.response.body = data['body']
    db.session.commit()
    return jsonify({
        "message": "Response updated",
        "Response": {'id': review.response.id, 'body': review.response.body,
                     'review_id': review.response.review_id, 'user_id': review.response.user_id
                     }})


@response.route('businesses/reviews/<reviewId>/response', methods=['DELETE'])
@login_required
def delete_response(current_user, reviewId):
    """Delete a response. Only the response owner can delete."""
    review = Review.query.filter_by(id=reviewId).first()
    if not review or review.response is None:
        return jsonify({"message": "Response not found"}), 401
    if review.response.user_id != current_user.id:
        return jsonify({"Error": "You can only delete your own response"}), 401
    db.session.delete(review.response)
    db.session.commit()
    return jsonify({"message": "Response deleted"}), 201