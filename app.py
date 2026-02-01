from flask import Flask, render_template, request, jsonify, Response
import yt_dlp
import re
import requests

app = Flask(__name__)

def is_valid_twitter_url(url):
    """TwitterまたはXのURLかどうかを確認"""
    pattern = r'https?://(twitter\.com|x\.com)/\w+/status/\d+'
    return bool(re.match(pattern, url))

def get_video_info(url):
    """yt-dlpを使って動画情報を取得"""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if not info:
                return None, "動画情報を取得できませんでした"
            
            # フォーマット情報を整理
            formats = []
            seen_heights = set()
            
            for f in info.get('formats', []):
                # 動画フォーマットのみ（音声のみは除外）
                if f.get('vcodec') == 'none':
                    continue
                    
                height = f.get('height', 0)
                video_url = f.get('url', '')
                
                if height and video_url and height not in seen_heights:
                    seen_heights.add(height)
                    formats.append({
                        'height': height,
                        'url': video_url,
                        'ext': f.get('ext', 'mp4'),
                        'filesize': f.get('filesize', 0)
                    })
            
            # 高さでソート（降順）
            formats.sort(key=lambda x: x['height'], reverse=True)
            
            # 目標の画質に近いものを選択
            target_heights = [720, 480, 360, 240]
            selected_formats = []
            
            for target in target_heights:
                # 目標に最も近いフォーマットを探す
                closest = None
                min_diff = float('inf')
                
                for f in formats:
                    diff = abs(f['height'] - target)
                    if diff < min_diff:
                        min_diff = diff
                        closest = f
                
                if closest and closest not in selected_formats:
                    selected_formats.append(closest)
            
            if not selected_formats and formats:
                selected_formats = formats[:4]
            
            # 各フォーマットにインデックスを追加（プロキシ用）
            for i, f in enumerate(selected_formats):
                f['index'] = i
            
            return {
                'title': info.get('title', 'Twitter Video'),
                'thumbnail': info.get('thumbnail', ''),
                'formats': selected_formats,
                'original_url': url
            }, None
            
    except Exception as e:
        return None, str(e)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/video-info', methods=['POST'])
def video_info():
    data = request.get_json()
    url = data.get('url', '')
    
    if not url:
        return jsonify({'error': 'URLを入力してください'}), 400
    
    if not is_valid_twitter_url(url):
        return jsonify({'error': '有効なTwitter/XのURLを入力してください'}), 400
    
    info, error = get_video_info(url)
    
    if error:
        return jsonify({'error': f'エラー: {error}'}), 400
    
    if not info or not info.get('formats'):
        return jsonify({'error': '動画が見つかりませんでした'}), 404
    
    return jsonify(info)

@app.route('/api/download', methods=['POST'])
def download_video():
    """動画をプロキシ経由でダウンロード"""
    data = request.get_json()
    video_url = data.get('video_url', '')
    filename = data.get('filename', 'twitter_video.mp4')
    
    if not video_url:
        return jsonify({'error': 'video_url is required'}), 400
    
    try:
        # Twitterの動画URLからストリーミングダウンロード
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://twitter.com/',
        }
        
        response = requests.get(video_url, headers=headers, stream=True)
        response.raise_for_status()
        
        def generate():
            for chunk in response.iter_content(chunk_size=8192):
                yield chunk
        
        return Response(
            generate(),
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'video/mp4',
            }
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
