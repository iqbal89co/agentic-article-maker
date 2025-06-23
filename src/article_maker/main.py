#!/usr/bin/env python
import sys
import warnings
import json

from datetime import datetime
from article_maker.crew import ArticleMaker
from flask import Flask, request, jsonify

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

app = Flask(__name__)

@app.route('/run', methods=['POST'])
def run():
    """
    Run the crew.
    """
    inputs = {
        'topic': request.json['topic'],
    }
    
    try:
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
        
        return jsonify({
            'success': True,
            'data': carousel_data,
            'total_slides': len(carousel_data),
            'message': 'Carousel generated successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'debug_info': {
                'raw_json': result.json if 'result' in locals() else None,
                'json_type': str(type(result.json)) if 'result' in locals() else None
            }
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
