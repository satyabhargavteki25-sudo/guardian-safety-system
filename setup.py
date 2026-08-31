from setuptools import setup, find_packages

setup(
    name="guardian-safety-system",
    version="1.0.0",
    description="AI-Powered Child Safety Monitoring System",
    author="Your Name",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pynput>=1.8.2",
        "pyautogui>=0.9.54",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "SpeechRecognition>=3.10.1",
        "opencv-python>=4.10.0.84",
        "numpy>=1.26.4",
    ],
)
