#!/usr/bin/env python3
"""
Simple web server to launch the pygame game from a browser
"""

from flask import Flask, jsonify, send_file
import subprocess
import sys
import os
from pathlib import Path

app = Flask(__name__)

GAME_DIR = Path(__file__).parent
GAME_FILE = GAME_DIR / "pygame_fighting_game.py"

@app.route('/')
def index():
    """Serve the web launcher HTML"""
    return send_file('web_game_launcher.html')

@app.route('/launch-game', methods=['POST'])
def launch_game():
    """Launch the pygame game"""
    try:
        if not GAME_FILE.exists():
            return jsonify({
                'success': False,
                'message': 'Game file not found'
            }), 404
        
        # Launch the game
        env = os.environ.copy()
        env['PYTHONUNBUFFERED'] = '1'
        
        process = subprocess.Popen(
            [sys.executable, str(GAME_FILE)],
            cwd=str(GAME_DIR),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True
        )
        
        # Give it a moment to start
        import time
        time.sleep(0.3)
        
        if process.poll() is None:
            return jsonify({
                'success': True,
                'message': 'Game launched! Check your screen for the game window.',
                'pid': process.pid
            })
        else:
            stdout, stderr = process.communicate()
            error_msg = stderr.decode() if stderr else stdout.decode()
            return jsonify({
                'success': False,
                'message': f'Game failed to start: {error_msg}'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error launching game: {str(e)}'
        }), 500

@app.route('/status')
def status():
    """Check game status"""
    try:
        result = subprocess.run(
            ['pgrep', '-f', 'pygame_fighting_game.py'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            return jsonify({
                'running': True,
                'pids': pids
            })
        else:
            return jsonify({
                'running': False
            })
    except:
        return jsonify({
            'running': False
        })

if __name__ == '__main__':
    print("=" * 60)
    print("🎮 Zen Samurai: Classroom Bushido - Web Launcher")
    print("=" * 60)
    print(f"\n✅ Server starting...")
    print(f"\n🌐 Open your browser to:")
    print(f"   http://localhost:5000")
    print(f"\n📊 Advanced launcher (Streamlit):")
    print(f"   http://localhost:8501")
    print(f"\n⌨️  Press Ctrl+C to stop the server")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
