#!/usr/bin/env python3
"""
PDF Converter Flask Application
Run this file to start the development server
"""
from app import create_app

app = create_app('production')

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )
