from flask import Flask, request, jsonify
from flask_cors import CORS
import queue
import threading

# Global variable to hold the queue reference
highlight_queue = None

def create_flask_app(queue_instance):
    global highlight_queue
    highlight_queue = queue_instance

    app = Flask(__name__)
    # Enable CORS for all routes and origins to allow browser extensions to communicate
    CORS(app, resources={r"/*": {"origins": "*"}})

    @app.route('/highlight', methods=['POST'])
    def receive_highlight():
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        # Support both 'text' (legacy) and 'context'
        context = data.get('context') or data.get('text', '').strip()
        question = data.get('question', '').strip()

        if context:
            if highlight_queue:
                # Put a dictionary into the queue
                highlight_queue.put({"context": context, "question": question})
                print(f"Received context: {context[:50]}... Question: {question}")
                return jsonify({"message": "Data received and queued"}), 200
            else:
                return jsonify({"error": "Server queue not initialized"}), 500
        
        return jsonify({"error": "No context provided"}), 400
    
    return app

def run_server(queue_instance, host, port):
    """
    Starts the Flask server.
    """
    app = create_flask_app(queue_instance)
    # use_reloader=False is important when running in a separate thread
    app.run(host=host, port=port, debug=False, use_reloader=False)
