#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from article_maker.crew import ArticleMaker

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

topic = "Personal Branding and how do you introduce yourself better to strangers"

def run():
    """
    Run the crew.
    """
    inputs = {
        'topic': topic,
    }
    
    try:
        ArticleMaker().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")