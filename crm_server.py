from flask import Flask, request, jsonify

app = Flask(__name__)

ENABLE_IP_RESTRICTION = False
ALLOWED_SAAS_IP = '10.0.0.50' #simulam un ip oficial Klue

VALID_TOKEN = 'oauth_token_klue_secret_98765'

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

def check_security(req):
    client_ip = req.headers.get('X-Simulated-IP', req.remote_addr)
    user_agent = req.headers.get('User-Agent')
    auth = req.headers.get('Authorization')

    if ENABLE_IP_RESTRICTION and client_ip != ALLOWED_SAAS_IP:
        print(f"Unauthorized IP: {client_ip} | UA: {user_agent}")
        return False, (jsonify({"error": "Unauthorized IP restricted by active OAuth policy"}), 403)

    if auth != f"Bearer {VALID_TOKEN}":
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
    
    if query in CRM_DATA:
        return jsonify({"records": CRM_DATA[query]})
    return jsonify({"error": "Invalid query"}), 400

if __name__ == '__main__':
    print("Starting CRM server on port 5001...")
    app.run(port=5001)