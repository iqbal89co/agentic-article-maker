#!/usr/bin/env python
import sys
import warnings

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
        return jsonify({
            'output': result.raw,
        })
    except Exception as e:
        return jsonify({
            'error': str(e),
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
