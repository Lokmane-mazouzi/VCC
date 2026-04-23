#auth.py
from flask import Blueprint, jsonify 
from auth.jwt_validator import generate_token 

auth_bp = Blueprint("auth" , __name__ , url_prefix="/auth") 

@auth_bp.route("/login" , methods=["POST"]) 
def login() :
    """ 
    Generate JWT token 
    --- 
    responses:
      200:
        description: JWT token 
        schema:
          type: object
          properties: 
            token:
              type: string
    """
    token = generate_token()
    return jsonify({"token": token})