import jwt 
import secrets

SECRET = "pdfa3_secret"

def generate_token():
    payload = {
        "user": "student",
        "iss": "pdf-a3-api"
    }
    return jwt.encode(payload, SECRET, algorithm="HS256") 

def validate_token(token):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except:
        return None