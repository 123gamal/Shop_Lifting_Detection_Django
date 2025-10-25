🛒 Shoplifting Detection System
A real-time video analysis system that detects shoplifting behavior using deep learning. Built with Django and powered by a fine-tuned R(2+1)D model, this application enables automated surveillance and suspicious activity detection in retail environments.

🎯 Features

Video Upload & Analysis: Upload surveillance videos for real-time shoplifting detection
AI-Powered Detection: Uses fine-tuned R(2+1)D (Residual 2+1D) CNN model for accurate behavioral analysis
Confidence Scoring: Provides confidence percentages for each prediction
Video Preview: Displays uploaded videos with automatic web-compatible conversion
User-Friendly Interface: Clean, modern web interface built with Django
Real-time Processing: Fast inference with optimized model architecture

🏗️ Architecture
Model

Base Architecture: R(2+1)D (Residual 2+1D Convolutional Network)
Training Dataset: Custom shoplifting behavior dataset
Task: Binary video classification (Shoplifting vs Normal behavior)
Framework: PyTorch

Backend

Framework: Django 5.2.7
Video Processing: MoviePy / FFmpeg
Model Inference: PyTorch
Storage: FileSystemStorage for uploaded videos

Frontend

Styling: Custom CSS with gradient backgrounds
Video Player: HTML5 with range request support
Responsive Design: Mobile-friendly interface

📋 Prerequisites

Python 3.10+
FFmpeg (for video processing)
4GB+ RAM recommended
GPU (optional, for faster inference)

🚀 Installation
1. Clone the Repository
bashgit clone https://github.com/yourusername/shoplifting-detection-django.git
cd shoplifting-detection-django
2. Create Virtual Environment
bashpython -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
3. Install Dependencies
bashpip install -r requirements.txt
4. Download the Pre-trained Model
The trained model is not included in the repository due to size constraints. Download it from:
📥 Download Model (Google Drive)
After downloading, place the model file in:
video_classification/classify/model/
The model file should be named according to your inference script (e.g., shoplifting_model.pth).
5. Install FFmpeg
Windows:

Download from FFmpeg Official Site
Extract and add bin folder to PATH
Or use Chocolatey: choco install ffmpeg

Mac:
bashbrew install ffmpeg
Linux:
bashsudo apt update
sudo apt install ffmpeg
Alternative (Python-based):
bashpip install moviepy  # Includes FFmpeg
6. Run Migrations
bashpython manage.py migrate
7. Start the Server
bashpython manage.py runserver
Visit http://127.0.0.1:8000 in your browser.
📁 Project Structure
video_classification/
├── classify/
│   ├── model/              # Place your trained model here
│   ├── templates/
│   │   └── index.html      # Main UI template
│   ├── views.py            # Django views & video processing
│   ├── inference.py        # Model inference logic
│   └── urls.py             # URL routing
├── media/                  # Uploaded videos (auto-created)
├── manage.py
└── requirements.txt
🎓 Model Training
The detection model was trained using a fine-tuned R(2+1)D architecture. For details on the training process, dataset preparation, and model architecture, check out the training notebook:
📓 View Training Notebook
Model Specifications

Input: Video clips (frame sequences)
Output: Binary classification with confidence score
Preprocessing: Frame extraction, resizing, normalization
Training Techniques: Transfer learning, data augmentation, fine-tuning

💻 Usage

Access the Application: Open http://127.0.0.1:8000 in your browser
Upload Video: Click "Choose File" and select a surveillance video (MP4, AVI, MOV, etc.)
Submit for Analysis: Click "Upload & Predict"
View Results:

Prediction result with confidence percentage
Video preview (automatically converted for web compatibility)


Supported Video Formats: MP4, AVI, MOV, MKV, WEBM

🔧 Configuration
Settings (video_classification/settings.py)
python# Media files configuration
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
MEDIA_URL = '/media/'

# Adjust these based on your needs
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB
Model Configuration (classify/inference.py)
Update model paths and parameters in inference.py as needed.
🐛 Troubleshooting
Video Won't Play

Ensure FFmpeg is installed and in PATH
Check that video conversion is enabled
Try a different browser (Chrome/Edge recommended)

MoviePy Not Found
bashpip install moviepy
# Then restart Django server
Model Loading Error

Verify model file is in classify/model/ directory
Check model filename matches what's expected in inference.py
Ensure PyTorch is properly installed

Low Confidence Predictions

Model works best with clear, well-lit surveillance footage
Optimal video duration: 5-30 seconds
Ensure video contains relevant shoplifting behaviors

📊 Performance

Inference Speed: ~2-5 seconds per video (CPU)
Accuracy: Depends on video quality and training data
Supported Video Length: Up to 60 seconds recommended
Confidence Threshold: Results shown with percentage confidence

🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

Fork the repository
Create your feature branch (git checkout -b feature/AmazingFeature)
Commit your changes (git commit -m 'Add some AmazingFeature')
Push to the branch (git push origin feature/AmazingFeature)
Open a Pull Request

📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
👤 Author
Gamal

GitHub: @123gamal
Model Training Repository: Shop_Lifting_detection_using_R2Plus1D_Finetuned

🙏 Acknowledgments

R(2+1)D model architecture from PyTorch Video Models
Django framework for web application structure
MoviePy for video processing capabilities

📧 Contact
For questions, suggestions, or collaboration opportunities, please open an issue on GitHub.
