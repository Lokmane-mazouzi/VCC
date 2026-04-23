import base64 

def decode_base64(data):
    try:
        return base64.b64decode(data)
    except:
        return None
    
def encode_base64(data):
    try:
        return base64.b64encode(data).decode("utf-8")
    except:
        return None