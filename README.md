2nify - Image to Cartoon Transformation Tool
A web-based application that transforms your photos into Studio Ghibli-style artwork using Stable Diffusion. This Flask application provides an intuitive interface for converting regular images into beautiful cartoon-style artwork.

Features
🎨 Transform images into Studio Ghibli-style artwork

🌐 Web-based interface built with Flask

⚡ GPU acceleration support (with CPU fallback)

📱 Responsive design

🔒 Privacy-focused (images processed in memory)

📥 One-click download of results

Prerequisites
Python 3.8 or higher

pip (Python package manager)

For GPU support: NVIDIA GPU with CUDA-compatible drivers

Installation
Step 1: Clone or Download the Project
If you have the project files, navigate to the project directory:


cd path/to/2nify-project


Step 2: Create a Virtual Environment 

python -m venv venv

venv\Scripts\activate

Step 3: Install Dependencies
Create a requirements.txt file with the following content:


Flask==3.0.3
Pillow==10.4.0
numpy==2.1.2
opencv-python==4.10.0.84
torch==2.4.1+cpu
torchvision==0.19.1+cpu
diffusers==0.30.3
transformers==4.45.2
accelerate==1.0.1
safetensors==0.4.5
huggingface-hub==0.25.2
Then install all packages:


pip install -r requirements.txt
OR install packages individually:


pip install Flask==3.0.3
pip install Pillow==10.4.0
pip install numpy==2.1.2
pip install opencv-python==4.10.0.84
pip install torch==2.4.1+cpu torchvision==0.19.1+cpu --index-url https://download.pytorch.org/whl/cpu
pip install diffusers==0.30.3
pip install transformers==4.45.2
pip install accelerate==1.0.1
pip install safetensors==0.4.5
pip install huggingface-hub==0.25.2
Step 4: Set Up Project Structure
Ensure your project has the following structure:

2nify-project/
├── app.py              (your main Flask application)
├── static/
│   ├── new1.svg        (logo file)
│   ├── new.jpg         (sample image 1)
│   └── ghibli_image (5).jpg  (sample image 2)
└── requirements.txt
└── README.md
Running the Application
Step 1: Activate Virtual Environment


venv\Scripts\activate

Step 2: Run the Flask Application

python app.py
Step 3: Access the Application
Open your web browser and go to:


http://localhost:5000
Usage
Home Page: Visit the home page to see examples and project information

Start Generator: Click "START GENERATOR" in the navigation bar

Upload Image: Select an image file from your device

Process: Click "Cartoonify!" to transform your image

Download: Save your transformed image using the download button

Important Notes
GPU Support (Optional)
If you have an NVIDIA GPU and want to use it for faster processing, replace the CPU-only PyTorch installation with the CUDA version:


pip uninstall torch torchvision
pip install torch==2.4.1+cu124 torchvision==0.19.1+cu124 --index-url https://download.pytorch.org/whl/cu124
First Run
On the first run, the application will download the Stable Diffusion model (approximately 2-4GB). This may take several minutes depending on your internet connection.

Model Download
The application uses the nitrosocke/Ghibli-Diffusion model from Hugging Face Hub. It will be automatically downloaded on first use.

Troubleshooting
Common Issues
Port already in use:




The application includes a mock mode for systems with limited resources

Consider using smaller images or upgrading your hardware for better performance

Missing static files:

Ensure the static folder exists with the required image files

Update the file paths in the code if you're using different filenames

Verifying Installation
Check if all packages are installed correctly:


pip list
You should see all the required packages with their specified versions.

Development
The main application logic is in app.py

HTML templates are defined as strings within the Python code

Static assets (images, CSS) are served from the static/ directory

The application uses a mock pipeline when GPU is not available

License
This project is for educational and demonstration purposes. Please respect the licenses of the underlying models and libraries.

Support
If you encounter any issues:

Ensure all dependencies are installed correctly

Check that you're using Python 3.8 or higher

Verify your virtual environment is activated

Check the console for error messages when running the application

Enjoy transforming your images with 2nify! 🎨