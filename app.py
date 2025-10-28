# app.py
from flask import Flask, render_template, request, jsonify, send_file
import os
from master_agent import MasterAgent

app = Flask(__name__)

# In-memory sessions (for demo)
sessions = {}

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    print("Received data:", data)  # DEBUG: Check session_id in terminal
    session_id = data.get('session_id', 'default')
    user_msg = data['message']

    if session_id not in sessions:
        sessions[session_id] = MasterAgent()

    master = sessions[session_id]
    bot_reply = master.process_message(user_msg)
    state = master.get_state()

    resp = {"reply": bot_reply, "state": state}
    if state.get("sanction_letter_url"):
        resp["sanction_letter"] = state["sanction_letter_url"]

    return jsonify(resp)

@app.route('/<path:filename>')
def download_file(filename):
    # Handle static files (PDFs)
    if os.path.exists(filename):
        return send_file(filename)
    else:
        return "File not found", 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)