from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
from flask import Flask, jsonify
from flask_cors import CORS
import os
import time

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({
        'service': 'YouTube Transcript Backend',
        'status': 'running',
        'version': '1.3.0'
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/transcript/<video_id>')
def get_transcript(video_id):
    # Try multiple times with delays
    max_attempts = 3
    
    for attempt in range(max_attempts):
        try:
            print(f"📥 Attempt {attempt + 1}/{max_attempts} for: {video_id}")
            
            # Add delay between attempts (helps with rate limiting)
            if attempt > 0:
                time.sleep(2)
            
            # Try to get any available transcript
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            
            full_transcript = ' '.join([item['text'] for item in transcript_list])
            
            print(f"✅ Success on attempt {attempt + 1}! Length: {len(full_transcript)}")
            
            return jsonify({
                'success': True,
                'video_id': video_id,
                'transcript': full_transcript,
                'length': len(full_transcript),
                'attempt': attempt + 1
            })
            
        except TranscriptsDisabled:
            return jsonify({
                'success': False,
                'error': 'Transcripts are disabled for this video',
                'video_id': video_id
            }), 404
            
        except NoTranscriptFound:
            return jsonify({
                'success': False,
                'error': 'No transcript found for this video',
                'video_id': video_id
            }), 404
            
        except VideoUnavailable:
            return jsonify({
                'success': False,
                'error': 'Video is unavailable',
                'video_id': video_id
            }), 404
            
        except Exception as e:
            error_msg = str(e)
            print(f"⚠️ Attempt {attempt + 1} failed: {error_msg}")
            
            if attempt == max_attempts - 1:
                # Last attempt failed
                return jsonify({
                    'success': False,
                    'error': f'All {max_attempts} attempts failed: {error_msg}',
                    'video_id': video_id
                }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
