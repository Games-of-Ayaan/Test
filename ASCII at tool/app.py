from flask import Flask, request, jsonify, render_template
from PIL import Image, ImageFont, ImageDraw
import cv2, os, tempfile, numpy as np
from werkzeug.utils import secure_filename

app = Flask(__name__)

def image_to_ascii(image, new_width=80):
    # grayscale & resize
    width, height = image.size
    aspect_ratio = height / width
    new_height = int(aspect_ratio * new_width * 0.55)
    image = image.resize((new_width, new_height)).convert('L')

    pixels = np.array(image)
    chars = np.asarray(list(" .:-=+*#%@"))
    # normalize pixels to len(chars)
    norm = (pixels / 255) * (len(chars)-1)
    ascii_str = "\n".join("".join(chars[norm[y].astype(int)]) for y in range(norm.shape[0]))
    return ascii_str

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    file = request.files['file']
    filename = secure_filename(file.filename)

    if filename.endswith(('.txt', '.md')):
        # TEXT FILE
        text = file.read().decode('utf-8', errors='ignore')
        big_ascii = "\n".join([line.upper() for line in text.splitlines()])
        return big_ascii

    elif filename.endswith(('.png', '.jpg', '.jpeg', '.gif')):
        # IMAGE FILE
        img = Image.open(file)
        ascii_art = image_to_ascii(img, new_width=80)
        return ascii_art

    elif filename.endswith(('.mp4', '.avi', '.mov')):
        # VIDEO FILE
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
        file.save(tmp.name)
        tmp.close()

        cap = cv2.VideoCapture(tmp.name)
        ascii_frames = []
        count = 0
        while True:
            ret, frame = cap.read()
            if not ret or count >= 50:
                break
            image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            ascii_frames.append(image_to_ascii(image, new_width=80))
            count += 1
        cap.release()
        os.remove(tmp.name)
        return jsonify({"frames": ascii_frames})

    else:
        return 'Unsupported file type'

if __name__ == '__main__':
    app.run(debug=True)
