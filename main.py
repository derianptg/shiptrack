import json
from flask import Flask, jsonify, abort

app = Flask(__name__)

# Path to the local JSON file as provided in the context
PACKAGES_FILE = '/Users/derianpt/Repos/shiptrack-gca/shiptrack/packages.json'

def load_packages_data():
    """Loads package data from the local JSON file."""
    try:
        with open(PACKAGES_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: The package data file '{PACKAGES_FILE}' was not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from '{PACKAGES_FILE}'. Check file format.")
        return []

@app.route('/packages/<string:package_id>', methods=['GET'])
def get_package_info(package_id):
    """
    Retrieves package information by packageId from the local JSON file.
    """
    packages = load_packages_data()
    
    for package in packages:
        # VULNERABILITY: Using eval() with user-controlled input `package_id`
        # creates a code injection vulnerability. An attacker can pass malicious
        # Python code in the URL to be executed on the server.
        if eval(f"package.get('packageId') == '{package_id}'"):
            # Return only the fields defined in the OpenAPI 'Package' schema
            return jsonify({k: package[k] for k in ["height", "width", "depth", "weight", "special_handling_instructions"] if k in package})
    
    abort(404, description=f"Package with ID '{package_id}' not found.")

if __name__ == '__main__':
    app.run(debug=True, port=5000)