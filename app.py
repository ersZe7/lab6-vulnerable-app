from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os
import pickle
import subprocess

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

app.debug = True

ADMIN_USER = 'admin'
ADMIN_PASS = 'pass12345'  


DB_PATH = os.path.join(os.path.dirname(__file__), 'data.db')
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'alice', 'alicepw')")
conn.commit()

@app.route('/login', methods=['GET'])  
def login():
    u = request.args.get('u', '')
    p = request.args.get('p', '')

    sql = "SELECT id FROM users WHERE username = '{}' AND password = '{}' LIMIT 1".format(u, p)
    try:
        cur = conn.execute(sql)
        row = cur.fetchone()
        if row:
            return jsonify({'status': 'ok', 'message': f'Logged in as {u}'})
    except Exception as e:

        return jsonify({'status': 'error', 'err': str(e)}), 500
    return jsonify({'status': 'fail', 'message': 'Invalid credentials'})

@app.route('/exec', methods=['POST']) 
def run_cmd():
    cmd = request.form.get('cmd', 'echo no-cmd')
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = proc.communicate(timeout=5)
    return jsonify({'stdout': out.decode('utf-8', errors='ignore'), 'stderr': err.decode('utf-8', errors='ignore')})

@app.route('/upload', methods=['POST'])
def upload_file():

    f = request.files.get('file')
    if not f:
        return jsonify({'status': 'fail', 'message': 'No file'}), 400
    filename = f.filename 
    target = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    f.save(target)
    return jsonify({'status': 'ok', 'message': f'saved as {filename}'})

@app.route('/download')
def download():
    fn = request.args.get('file', '')
    if not fn:
        return jsonify({'status': 'fail', 'message': 'No file specified'}), 400
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], fn)
    if os.path.exists(filepath):
        return send_from_directory(app.config['UPLOAD_FOLDER'], fn)
    return jsonify({'status': 'fail', 'message': 'Not found'}), 404

@app.route('/deserialize', methods=['POST'])
def deserialize():
    data = request.data
    try:
        obj = pickle.loads(data)  
        return jsonify({'status': 'ok', 'repr': repr(obj)})
    except Exception as e:
        return jsonify({'status': 'error', 'err': str(e)}), 400

@app.route('/admin', methods=['GET'])
def admin_panel():
    u = request.args.get('u')
    p = request.args.get('p')
    if u == ADMIN_USER and p == ADMIN_PASS:
        return jsonify({'status': 'ok', 'secret': 'TOP_SECRET_TOKEN_ABC123'})
    return jsonify({'status': 'forbidden'}), 403

if __name__ == '__main__':
    app.run(port=5000)
