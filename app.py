from flask import Flask, render_template
import subprocess
import sys

app = Flask(__name__)

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Start camera detection
@app.route("/start")
def start_detection():
    try:
        subprocess.Popen([sys.executable, "predict_live.py"])
        return """
        <html>
        <head>
            <title>Detection Started</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background: linear-gradient(135deg, #6dd5ed, #2193b0);
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                }
                .box {
                    background: white;
                    padding: 40px;
                    border-radius: 20px;
                    box-shadow: 0 8px 20px rgba(0,0,0,0.2);
                    text-align: center;
                }
                h2 {
                    color: #333;
                }
                a {
                    text-decoration: none;
                    color: white;
                    background: #2575fc;
                    padding: 10px 20px;
                    border-radius: 10px;
                    display: inline-block;
                    margin-top: 15px;
                }
            </style>
        </head>
        <body>
            <div class="box">
                <h2>📷 Camera detection started ✅</h2>
                <a href="/">⬅ Back to Home</a>
            </div>
        </body>
        </html>
        """
    except Exception as e:
        return f"Error starting camera: {e}"

if __name__ == "__main__":
    app.run(debug=False)