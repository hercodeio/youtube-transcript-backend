from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({
        'service': 'YouTube Transcript Backend',
        'status': 'running',
        'version': '1.0.0'
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/transcript/<video_id>')
def get_transcript(video_id):
    try:
        print(f"📥 Request for video: {video_id}")
        
        # Try to get transcript with fallback languages
        try:
            # First try English
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
        except:
            # If English fails, try any available language
            print("⚠️ English not available, trying any language...")
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        
        # Combine all segments
        full_transcript = ' '.join([item['text'] for item in transcript_list])
        
        print(f"✅ Success! Length: {len(full_transcript)} chars")
        
        return jsonify({
            'success': True,
            'video_id': video_id,
            'transcript': full_transcript,
            'length': len(full_transcript),
            'segments': len(transcript_list)
        })
        
    except TranscriptsDisabled:
        error_msg = 'Transcripts are disabled for this video'
        print(f"⚠️ {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'error_type': 'transcripts_disabled',
            'video_id': video_id
        }), 404
        
    except NoTranscriptFound:
        error_msg = 'No transcript available for this video'
        print(f"⚠️ {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'error_type': 'no_transcript_found',
            'video_id': video_id
        }), 404
        
    except VideoUnavailable:
        error_msg = 'Video is unavailable or private'
        print(f"⚠️ {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'error_type': 'video_unavailable',
            'video_id': video_id
        }), 404
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Unexpected error: {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'error_type': 'unknown',
            'video_id': video_id
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
