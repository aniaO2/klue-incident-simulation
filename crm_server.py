import secrets
from flask import Flask, request, jsonify

app = Flask(__name__)

ENABLE_IP_RESTRICTION = True
ALLOWED_SAAS_IP = '10.0.0.50' #simulam un ip oficial Klue

ACTIVE_OAUTH_TOKENS = {} #baza de date cu token-uri emise dinamic

CRM_DATA = {
    "Account" : [
        {
            "id": "1",
            "name": "Actimel Inc.",
            "revenue": "$5.000.000"
        },
        {
            "id": "2",
            "name": "Danone SRL",
            "revenue": "$10.000.000"
        }
    ],
    "Contact" : [
        {
            "id": "101",
            "name": "Maria Ionescu",
            "email": "ceo@actimel.com"
        },
        {
            "id": "102",
            "name": "Ion Popescu",
            "email": "director@danone.com"
        }
    ],
    "Opportunity" : [
        {
            "id": "201",
            "name": "Licenta Enterprise 2027",
            "amount": "$500.000"
        }
    ]
}

@app.route('/oauth2/token', methods=['POST'])
def issue_oauth_token():
    client_id = request.json.get('client_id')
    access_token = f"00D5g000008_{secrets.token_hex(16)}"
    refresh_token = f"5Aep861_{secrets.token_hex(16)}"

    ACTIVE_OAUTH_TOKENS[access_token] = client_id
    print(f"[LOG CRM] Issued new OAuth token for '{client_id}':  {access_token[:18]}...")
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "Bearer"
    })

def check_security(req):
    client_ip = req.headers.get('X-Simulated-IP', req.remote_addr)
    user_agent = req.headers.get('User-Agent')
    auth = req.headers.get('Authorization').replace('Bearer ', '')

    if ENABLE_IP_RESTRICTION and client_ip != ALLOWED_SAAS_IP:
        print(f"Unauthorized IP: {client_ip} | UA: {user_agent}")
        return False, (jsonify({"error": "Unauthorized IP restricted by active OAuth policy"}), 403)

    if auth not in ACTIVE_OAUTH_TOKENS:
        return False, (jsonify({"error": "Invalid OAuth token"}), 401)

    return True, client_ip

@app.route('/services/data/<version>/sobjects', methods=['GET'])
def list_objects(version):
    ok, result = check_security(request)
    if not ok:
        return result
    print(f"[LOG CRM] IP: {result} | API: {version} | UA : {request.headers.get('User-Agent')} | Endpoint: /sobjects")
    return jsonify({"sobjects": list(CRM_DATA.keys())})

@app.route('/services/data/<version>/query', methods=['GET'])
def query_data(version):
    ok, result = check_security(request)
    if not ok:
        return result
    query = request.args.get('q')
    print(f"[LOG CRM] IP: {result} | API: {version} | UA : {request.headers.get('User-Agent')} | Endpoint: /query | Query: {query}")
    return jsonify({"records": CRM_DATA.get(query, [])})
    
    if query in CRM_DATA:
        return jsonify({"records": CRM_DATA[query]})
    return jsonify({"error": "Invalid query"}), 400

if __name__ == '__main__':
    print("Starting CRM server on port 5001...")
    app.run(port=5001)