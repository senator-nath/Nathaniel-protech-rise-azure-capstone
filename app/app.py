from flask import Flask, jsonify
app = Flask(__name__)
@app.route("/")
def home():
    return "<h1>Protech Rise Pilot Web App</h1><p>Deployed by Nathaniel Osana on Azure App Service (HTTPS)</p>"
@app.route("/health")
def health():
    return jsonify(status="healthy", service="protech-rise-webapp"), 200
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
