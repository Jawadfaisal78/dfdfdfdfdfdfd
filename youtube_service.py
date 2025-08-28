#!/usr/bin/env python3
"""
YouTube Download Service - Backend API for FlashFetch
Works like SaveFrom.net to extract direct download URLs from YouTube
"""

import json
import yt_dlp
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

class YouTubeExtractor:
    def __init__(self):
        self.ydl_opts = {
            'format': 'best[height<=720]/best',  # Prefer 720p or lower for faster downloads
            'noplaylist': True,
            'extract_flat': False,
            'quiet': True,
            'no_warnings': True,
        }
    
    def extract_info(self, url):
        """Extract video information and download URLs"""
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if not info:
                    raise Exception("Could not extract video information")
                
                # Get the best format
                if 'formats' in info and info['formats']:
                    # Find the best video+audio format
                    formats = info['formats']
                    best_format = None
                    
                    # Prefer formats with both video and audio
                    for fmt in formats:
                        if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                            if not best_format or (fmt.get('height', 0) > best_format.get('height', 0)):
                                best_format = fmt
                    
                    # Fallback to any format if no combined format found
                    if not best_format:
                        best_format = formats[0]
                    
                    download_url = best_format.get('url')
                else:
                    download_url = info.get('url')
                
                if not download_url:
                    raise Exception("No download URL found")
                
                # Clean filename
                title = info.get('title', 'video').strip()
                safe_title = re.sub(r'[^\w\s-]', '', title).strip()
                safe_title = re.sub(r'[-\s]+', '_', safe_title)
                
                ext = info.get('ext', 'mp4')
                filename = f"{safe_title}.{ext}"
                
                return {
                    'success': True,
                    'directUrl': download_url,
                    'filename': filename,
                    'title': title,
                    'duration': info.get('duration'),
                    'view_count': info.get('view_count'),
                    'uploader': info.get('uploader')
                }
                
        except Exception as e:
            logger.error(f"Error extracting video info: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

# Initialize extractor
extractor = YouTubeExtractor()

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'running',
        'service': 'FlashFetch YouTube Service',
        'version': '1.0.0'
    })

@app.route('/api/download', methods=['POST'])
def download_video():
    """Main endpoint for extracting YouTube download URLs"""
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL is required'
            }), 400
        
        url = data['url'].strip()
        if not url:
            return jsonify({
                'success': False,
                'error': 'URL cannot be empty'
            }), 400
        
        # Validate YouTube URL
        youtube_pattern = r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)'
        if not re.search(youtube_pattern, url):
            return jsonify({
                'success': False,
                'error': 'Invalid YouTube URL'
            }), 400
        
        logger.info(f"Processing YouTube URL: {url}")
        
        # Extract video information
        result = extractor.extract_info(url)
        
        if result['success']:
            logger.info(f"Successfully extracted: {result['title']}")
            return jsonify(result)
        else:
            logger.error(f"Extraction failed: {result['error']}")
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/info', methods=['POST'])
def get_video_info():
    """Get video information without download URL (faster)"""
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL is required'
            }), 400
        
        url = data['url'].strip()
        
        # Quick info extraction
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            return jsonify({
                'success': True,
                'title': info.get('title', 'Unknown'),
                'duration': info.get('duration'),
                'uploader': info.get('uploader'),
                'view_count': info.get('view_count')
            })
            
    except Exception as e:
        logger.error(f"Error getting video info: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("🚀 Starting FlashFetch YouTube Service...")
    print("📥 This service extracts YouTube download URLs like SaveFrom.net")
    print("🌐 CORS enabled for frontend integration")
    print("⚡ Running on http://localhost:5001")
    
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=False,
        threaded=True
    )