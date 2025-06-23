#!/usr/bin/env python
import sys
import warnings
import json
import threading
import uuid
from datetime import datetime
from article_maker.crew import ArticleMaker
from flask import Flask, request, jsonify

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

app = Flask(__name__)

# In-memory storage for task status and results
tasks = {}

# TODO: add  simple api key auth

def run_article_maker_task(task_id, topic):
    """
    Background function to run the ArticleMaker crew
    """
    try:
        # Update status to running
        tasks[task_id]['status'] = 'running'
        tasks[task_id]['started_at'] = datetime.now().isoformat()
        
        # Run the actual task
        inputs = {'topic': topic}
        result = ArticleMaker().crew().kickoff(inputs=inputs)
        
        # Get the JSON string
        json_string = result.json
        
        # Parse the outer JSON
        parsed_data = json.loads(json_string)
        
        # Handle different possible structures
        if isinstance(parsed_data, dict):
            # If it has a 'data' key, extract it
            if 'data' in parsed_data:
                carousel_data = parsed_data['data']
            # Otherwise, assume the whole dict is the data
            else:
                carousel_data = parsed_data
        elif isinstance(parsed_data, list):
            # If it's already a list, use it directly
            carousel_data = parsed_data
        else:
            raise ValueError("Unexpected JSON structure")
        
        # Validate it's a list of slides
        if not isinstance(carousel_data, list):
            raise ValueError("Expected carousel data to be a list")
        
        # Update task with success
        tasks[task_id].update({
            'status': 'completed',
            'completed_at': datetime.now().isoformat(),
            'data': carousel_data,
            'total_slides': len(carousel_data),
            'message': 'Carousel generated successfully'
        })
        
    except Exception as e:
        # Update task with error
        tasks[task_id].update({
            'status': 'failed',
            'completed_at': datetime.now().isoformat(),
            'error': str(e),
            'debug_info': {
                'raw_json': result.json if 'result' in locals() else None,
                'json_type': str(type(result.json)) if 'result' in locals() else None
            }
        })

@app.route('/run', methods=['POST'])
def run():
    """
    Start a background task to run the crew.
    Returns immediately with a task_id for status tracking.
    """
    if not request.json or 'topic' not in request.json:
        return jsonify({
            'success': False,
            'error': 'Topic is required'
        }), 400
    
    topic = request.json['topic']
    
    # Generate unique task ID
    task_id = str(uuid.uuid4())
    
    # Initialize task status
    tasks[task_id] = {
        'task_id': task_id,
        'status': 'pending',
        'topic': topic,
        'created_at': datetime.now().isoformat(),
        'started_at': None,
        'completed_at': None
    }
    
    # Start background thread
    thread = threading.Thread(
        target=run_article_maker_task,
        args=(task_id, topic)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'success': True,
        'task_id': task_id,
        'status': 'pending',
        'message': 'Task started successfully. Use /status/<task_id> to check progress.'
    }), 202

@app.route('/status/<task_id>', methods=['GET'])
def get_status(task_id):
    """
    Get the status of a background task.
    """
    if task_id not in tasks:
        return jsonify({
            'success': False,
            'error': 'Task not found'
        }), 404
    
    task = tasks[task_id]
    
    # Return different response based on status
    if task['status'] == 'completed':
        return jsonify({
            'success': True,
            'task_id': task_id,
            'status': task['status'],
            'data': task['data'],
            'total_slides': task['total_slides'],
            'message': task['message'],
            'created_at': task['created_at'],
            'started_at': task['started_at'],
            'completed_at': task['completed_at']
        })
    elif task['status'] == 'failed':
        return jsonify({
            'success': False,
            'task_id': task_id,
            'status': task['status'],
            'error': task['error'],
            'debug_info': task.get('debug_info'),
            'created_at': task['created_at'],
            'started_at': task['started_at'],
            'completed_at': task['completed_at']
        })
    else:  # pending or running
        return jsonify({
            'success': True,
            'task_id': task_id,
            'status': task['status'],
            'topic': task['topic'],
            'created_at': task['created_at'],
            'started_at': task.get('started_at'),
            'message': f'Task is {task["status"]}'
        })

@app.route('/tasks', methods=['GET'])
def list_tasks():
    """
    List all tasks (useful for debugging)
    """
    return jsonify({
        'success': True,
        'tasks': list(tasks.values())
    })

@app.route('/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """
    Delete a task from memory
    """
    if task_id not in tasks:
        return jsonify({
            'success': False,
            'error': 'Task not found'
        }), 404
    
    del tasks[task_id]
    return jsonify({
        'success': True,
        'message': 'Task deleted successfully'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)