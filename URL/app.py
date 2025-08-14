from flask import Flask, request, redirect, render_template, flash, jsonify # type: ignore
import string
import random
import hashlib

app = Flask(__name__)
app.secret_key = 'your-secret-key'

url_map = {}

def generate_short_code(url):
    hash_object = hashlib.md5(url.encode()).hexdigest()
    return hash_object[:6]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    long_url = data.get('url')

    if not long_url:
        return jsonify({'error': 'No URL provided'}), 400

    if not long_url.startswith(('http://', 'https://')):
        long_url = 'http://' + long_url

    for code, url in url_map.items():
        if url == long_url:
            return jsonify({'short_url': request.url_root + code})

    short_code = generate_short_code(long_url)
    while short_code in url_map:
        short_code = ''.join(random.choices(string.ascii_letters + string.digits, k=6))

    url_map[short_code] = long_url
    return jsonify({'short_url': request.url_root + short_code})

@app.route('/<short_code>')
def redirect_url(short_code):
    long_url = url_map.get(short_code)
    if long_url:
        return redirect(long_url)
    return 'Invalid or expired short URL.', 404

if __name__ == '__main__':
    app.run(debug=True)
