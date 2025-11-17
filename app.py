import os
from flask import Flask, request, render_template_string, send_file, url_for
import torch
from diffusers import StableDiffusionImg2ImgPipeline
from PIL import Image
import numpy as np
import cv2
from io import BytesIO
import base64

app = Flask(__name__)



device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

if device == "cuda":
    print(f"GPU detected: {torch.cuda.get_device_name(0)}")

pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
    "nitrosocke/Ghibli-Diffusion",
    torch_dtype=torch.float16,      
    safety_checker=None
)
pipe = pipe.to(device)
pipe.enable_attention_slicing()     
    
def encode_image_to_base64(pil_img: Image.Image) -> str:
    buf = BytesIO()
    
    pil_img.save(buf, format="PNG") 
    img_b64 = buf.getvalue()
    return base64.b64encode(img_b64).decode()


def cartoonify(pil_img: Image.Image) -> Image.Image:
    try:
        
        img = pil_img.resize((512, 512), Image.Resampling.LANCZOS)

        prompt = "Ghibli style, studio ghibli anime artwork, highly detailed, vibrant colors"

        
        if isinstance(pipe, StableDiffusionImg2ImgPipeline):
            with torch.inference_mode():
                out = pipe(
                    prompt=prompt,
                    image=img,
                    strength=0.6,
                    guidance_scale=7.5,
                    num_inference_steps=15
                ).images[0]
        else:
            out = pipe(
                prompt=prompt,
                image=img,
                strength=0.6,
                guidance_scale=7.5,
                num_inference_steps=20
            )[0] 

        return out
    except Exception as e:
        
        raise RuntimeError(f"Generation failed: {e}")



HOME_HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2nify - Toonify your images</title>
    
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
    
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Montserrat', sans-serif; 
        }

        nav {
            background-color: #F8F9FA; 
            border-bottom: 1px solid #dee2e6;
            height: 60px;
            width: 100%;
            position: fixed;
            top: 0;
            left: 0;
            z-index: 10;
            border-radius: 0; 
        }

        nav ul {
            position: relative; 
            height: 100%;
            width: 100%;
            padding: 0 20px;
            display: flex;
            justify-content: space-between; 
            align-items: center;
        }

        .nav-left {
            display: flex;
            align-items: center;
            height: 100%;
        }
        
        .center{
            display: flex;
            justify-content: center; 
            flex-grow: 1; 
        }

        .loginbox {
            display: flex;
            align-items: center;
            justify-content: right;
        }

        nav ul li {
            color: #212529; 
            list-style: none;
            font-weight: 600; 
            font-size: 1.0em; 
            margin: 0 15px;
        }
        
        .loginbox li {
            margin: 0 5px;
            font-size: 1em;
            font-weight: 600;
        }

        .items1 img {
            height: 40px; 
            vertical-align: middle;
            margin-right: 50px;
        }
        
        .nav-link-btn {
            height: 36px;
            padding: 0 12px;
            background-color: transparent;
            color: #212529; 
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid transparent;
            border-radius: 4px;
            transition: all 0.2s ease-in-out;
            margin: 0;
            text-decoration: none; /* Ensure <a> tags look like buttons */
            display: inline-flex;
            align-items: center;
        }
        .nav-link-btn.home {
            border: none;
            padding: 0; 
            background: none;
        }

        .nav-link-btn:hover {
            background-color: #e9ecef; 
            color: #007BFF; 
            border: 1px solid #007BFF;
            box-shadow: none;
        }
        
        .sign, .login, .home {
            height: 36px;
            width: auto;
            padding: 0 12px;
            font-size: 1em;
        }

        .premium {
            background-color: #007BFF; 
            color: #ffffff;
            height: 36px;
            border-radius: 4px;
            border: 1px solid #007BFF;
            transition: all 0.2s ease-in-out;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            padding: 0 10px;
            display: inline-flex;
            align-items: center;
            text-decoration: none;
        }

        .premium:hover {
            background-color: transparent;
            color: #007BFF;
            border: 1px solid #007BFF;
            box-shadow: none;
        }

        main {
            display: flex;
            align-items: center;
            background-color: #1A2A4F; 
            padding-top: 60px; 
            min-height: 100vh;
            width: 100vw;
        }

        .left-container{
            height: calc(100vh - 60px); 
            width: 500px; 
            text-align: center;
            padding: 100px 50px;
            background-color: #F8F9FA; 
            margin-top: 0; 

            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }

        .left-container h1 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 3.5em; 
            line-height: 1.1;
            color: #212529;
            margin-bottom: 20px;
        }

        .left-container h5 {
            font-size: 1.1em;
            font-weight: 400;
            color: #495057; 
            margin-bottom: 30px;
        }

        .start{
            margin: 40px;
            height: 50px; 
            width: 250px; 
            border-radius: 50px; 
            font-weight: bold;
            font-size: 1.2em;
            
            background-color: #007BFF; /* Electric Blue */
            color: #FFFFFF;
            border: none;
            cursor: pointer;
            transition: all 0.3s ease-in-out;
            text-decoration: none; /* Make button act as a link */
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .start:hover {
            background-color: #FFC107; /* Sunny Yellow */
            color: #212529;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }

        .right-container{
            height: calc(100vh - 60px); 
            background-color: #3B5998; /* Secondary Blue/Purple */
            width: calc(100vw - 500px); 
            display: flex;
            justify-content: space-evenly; /* Distribute items with space around them */
            align-items: center;
            padding: 20px;
        }

        .right-container .image-wrapper {
            display: flex; 
            justify-content: center;
            align-items: center;
            height: 100%; 
            flex-shrink: 1; 
            max-width: 45%; 
        }

        /* Image styling */
        .right-container img {
            max-width: 100%; 
            max-height: 100%; 
            object-fit: contain; 
            border-radius: 8px; 
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3); 
        }
        .right-container .arrow {
            font-size: 3em; 
            color: #FFC107; /* Sunny Yellow */
            margin: 0 20px; 
            align-self: center; 
            font-weight: bold;
            text-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
        }
        
        .uploader-main {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            min-height: calc(100vh - 60px); 
            background-color: #1A2A4F; 
            padding: 80px 20px 20px 20px;
            color: #F8F9FA;
        }

        .uploader-card {
            background-color: #F8F9FA;
            color: #212529;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
            max-width: 600px;
            width: 100%;
        }

        .uploader-card h1 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 2.5em;
            margin-bottom: 10px;
            color: #007BFF;
        }
        
        .uploader-card p {
            font-size: 1.1em;
            margin-bottom: 25px;
        }
        
        .uploader-card form {
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        input[type="file"] {
            margin-bottom: 20px;
            padding: 10px;
            border: 1px solid #dee2e6;
            border-radius: 5px;
            background-color: #ffffff;
            width: 80%;
            cursor: pointer;
        }

        .upload-btn {
            height: 45px;
            width: 200px; 
            border-radius: 50px; 
            font-weight: bold;
            font-size: 1.1em;
            background-color: #007BFF; 
            color: #FFFFFF;
            border: none;
            cursor: pointer;
            transition: all 0.3s ease-in-out;
            margin-top: 10px;
            text-decoration: none; 
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .upload-btn:hover {
            background-color: #FFC107; 
            color: #212529;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }

        .result-area {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px dashed #dee2e6;
            text-align: center;
        }

        .result-area h2 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 2em;
            margin-bottom: 15px;
        }

        .result-area .image-set {
            display: flex;
            justify-content: space-evenly;
            align-items: center;
            margin-top: 20px;
        }
        
        .result-area .image-set img {
            max-width: 45%;
            height: auto; 
            border: 4px solid #007BFF; 
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        }
        
        .result-area .image-set .original-img {
            border-color: #495057; 
        }
        
        .result-area .arrow {
            font-size: 2.5em; 
            color: #007BFF; 
            margin: 0 10px; 
        }

    </style>
</head>

<body>
    <header>
        <nav>
            <ul>
                <div class="nav-left">
                    <li class="items items1"><a href="{{ url_for('index') }}"><img src="{{ url_for('static', filename='new1.svg') }}" alt="Logo"></a></li>
                </div>
                <div class="center">
                    <li class="items items2"><a href="{{ url_for('index') }}" class="nav-link-btn home">HOME</a></li>
                </div>

                <div class="loginbox">
                    <li class="items items2"><a href="{{ url_for('show_uploader') }}" class="premium">START GENERATOR</a></li>
                    <li class="items items3"><button class="nav-link-btn login">LOGIN</button></li>
                </div>
            </ul>
        </nav>
    </header>
    <main>
        <div class="left-container">
            <h1>
                Transform your images<br>into trendy cartoon<br>
                arts.
            </h1>
            <h5>Follow new trends without worrying about your privacy.</h5>
            <a href="{{ url_for('show_uploader') }}" class="start">Start the Generator!</a>
        </div>
        <div class="right-container">
            <div class="image-wrapper">
                <img src="{{ url_for('static', filename='new.webp') }}" alt="Original image before toonification">
            </div>
            
            <div class="arrow">→</div> 
            
            <div class="image-wrapper">
                <img src="{{ url_for('static', filename='ghibli_image (5).png') }}" alt="Toonified image result">
            </div>
        </div>
    </main>
</body>
</html>
"""

UPLOADER_HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2nify - Cartoonize Your Image</title>
    
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
    
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Montserrat', sans-serif; 
        }

        nav {
            background-color: #F8F9FA; 
            border-bottom: 1px solid #dee2e6;
            height: 60px;
            width: 100%;
            position: fixed;
            top: 0;
            left: 0;
            z-index: 10;
            border-radius: 0; 
        }

        nav ul {
            position: relative; 
            height: 100%;
            width: 100%;
            padding: 0 20px;
            display: flex;
            justify-content: space-between; 
            align-items: center;
        }

        .nav-left {
            display: flex;
            align-items: center;
            height: 100%;
        }
        
        .center{
            display: flex;
            justify-content: center; 
            flex-grow: 1; 
        }

        .loginbox {
            display: flex;
            align-items: center;
            justify-content: right;
        }

        nav ul li {
            color: #212529; 
            list-style: none;
            font-weight: 600; 
            font-size: 1.0em; 
            margin: 0 15px;
        }
        
        .loginbox li {
            margin: 0 5px;
            font-size: 1em;
            font-weight: 600;
        }

        .items1 img {
            height: 40px; 
            vertical-align: middle;
            margin-right: 50px;
        }
        
        .nav-link-btn {
            height: 36px;
            padding: 0 12px;
            background-color: transparent;
            color: #212529; 
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid transparent;
            border-radius: 4px;
            transition: all 0.2s ease-in-out;
            margin: 0;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
        }
        
        .nav-link-btn.home {
            border: none;
            padding: 0; 
            background: none;
        }

        .nav-link-btn:hover {
            background-color: #e9ecef; 
            color: #007BFF; 
            border: 1px solid #007BFF;
            box-shadow: none;
        }

        .premium {
            background-color: #007BFF; 
            color: #ffffff;
            height: 36px;
            border-radius: 4px;
            border: 1px solid #007BFF;
            transition: all 0.2s ease-in-out;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            padding: 0 10px;
            display: inline-flex; 
            align-items: center;
            text-decoration: none; 
        }

        .premium:hover {
            background-color: transparent;
            color: #007BFF;
            border: 1px solid #007BFF;
            box-shadow: none;
        }

        .uploader-main {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            min-height: calc(100vh - 60px); 
            background-color: #1A2A4F; 
            padding: 80px 20px 20px 20px;
            color: #F8F9FA;
        }

        .uploader-card {
            background-color: #F8F9FA;
            color: #212529;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
            max-width: 600px;
            width: 100%;
        }

        .uploader-card h1 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 2.5em;
            margin-bottom: 10px;
            color: #007BFF;
        }
        
        .uploader-card p {
            font-size: 1.1em;
            margin-bottom: 25px;
        }
        
        .uploader-card form {
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        input[type="file"] {
            margin-bottom: 20px;
            padding: 10px;
            border: 1px solid #dee2e6;
            border-radius: 5px;
            background-color: #ffffff;
            width: 80%;
            cursor: pointer;
        }

        .upload-btn {
            height: 45px;
            width: 200px; 
            border-radius: 50px; 
            font-weight: bold;
            font-size: 1.1em;
            background-color: #007BFF; 
            color: #FFFFFF;
            border: none;
            cursor: pointer;
            transition: all 0.3s ease-in-out;
            margin-top: 10px;
            text-decoration: none; 
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .upload-btn:hover {
            background-color: #FFC107; 
            color: #212529;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }

        .result-area {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px dashed #dee2e6;
            text-align: center;
        }

        .result-area h2 {
            font-family: 'Bebas Neue', sans-serif;
            font-size: 2em;
            margin-bottom: 15px;
        }

        .result-area .image-set {
            display: flex;
            justify-content: space-evenly;
            align-items: center;
            margin-top: 20px;
        }
        
        .result-area .image-set img {
            max-width: 45%;
            height: auto; 
            border: 4px solid #007BFF; 
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        }
        
        .result-area .image-set .original-img {
            border-color: #495057; 
        }
        
        .result-area .arrow {
            font-size: 2.5em; 
            color: #007BFF; 
            margin: 0 10px; 
        }

    </style>
</head>

<body>
    <header>
        <nav>
            <ul>
                <div class="nav-left">
                    <li class="items items1"><a href="{{ url_for('index') }}"><img src="{{ url_for('static', filename='new1.svg') }}" alt="Logo"></a></li>
                </div>
                <div class="center">
                    <li class="items items2"><a href="{{ url_for('index') }}" class="nav-link-btn home">HOME</a></li>
                </div>

                <div class="loginbox">
                    <li class="items items2"><a href="{{ url_for('show_uploader') }}" class="premium">START GENERATOR</a></li>
                    <li class="items items3"><button class="nav-link-btn login">LOGIN</button></li>
                </div>
            </ul>
        </nav>
    </header>
    <main class="uploader-main">
        <div class="uploader-card">
            <h1>2nify - Cartoonize Your Image</h1>
            <p>Upload an image to transform it into a Studio Ghibli style masterpiece. It's fast, free, and magical!</p>
            
            <form action="{{ url_for('cartoonify_route') }}" method="post" enctype="multipart/form-data">
                <input type="file" name="image" accept="image/*" required>
                <button type="submit" class="upload-btn">Cartoonify!</button>
            </form>

            {% if result %}
            <div class="result-area">
                <h2>Your Toonified Result</h2>
                <div class="image-set">
                    {% if original_image %}
                    <img src="data:image/png;base64,{{ original_image }}" alt="Original Image" class="original-img">
                    <div class="arrow">→</div>
                    {% endif %}
                    
                    <img src="data:image/png;base64,{{ result }}" alt="Ghibli result">
                </div>
                <a href="data:image/png;base64,{{ result }}" download="toonify_result.png" class="upload-btn" style="margin-top:20px;">Download Result</a>
            </div>
            {% endif %}
        </div>
    </main>
</body>
</html>
"""



@app.route("/", methods=["GET"])
def index():
    return render_template_string(HOME_HTML_TEMPLATE)

@app.route("/cartoonify", methods=["GET"])
def show_uploader():
    return render_template_string(UPLOADER_HTML_TEMPLATE)


@app.route("/cartoonify", methods=["POST"])
def cartoonify_route():
    if "image" not in request.files:
        return "No file uploaded", 400

    file = request.files["image"]
    if file.filename == "":
        return "Empty filename", 400

    
    original_pil_img = Image.open(file.stream).convert("RGB")
    
    
    original_img_str = encode_image_to_base64(original_pil_img)

    
    try:
        result_img = cartoonify(original_pil_img)
    except RuntimeError as e:
        return str(e), 500

    
    result_img_str = encode_image_to_base64(result_img)

    
    return render_template_string(
        UPLOADER_HTML_TEMPLATE, 
        result=result_img_str, 
        original_image=original_img_str
    )


if __name__ == "__main__":
   
    app.run(host="0.0.0.0", port=5000, debug=True)