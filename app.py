from flask import Flask, render_template, request
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    url = request.form['url'].strip().lower()

    risk = 0

    if '@' in url:
        risk += 40

    if len(url) > 75:
        risk += 20

    suspicious_words = [
        "login",
        "verify",
        "secure",
        "account",
        "update",
        "bank"
    ]

    for word in suspicious_words:
        if word in url:
            risk += 10

    try:
        test_url = url

        if not url.startswith("http"):
            test_url = "https://" + url

        response = requests.get(test_url, timeout=5)

        if response.status_code != 200:
            risk += 20

        soup = BeautifulSoup(response.text, "html.parser")

        if soup.title:
            page_title = soup.title.string.strip()
        else:
            page_title = "No Title Found"

    except:
        risk += 50
        page_title = "Website Not Reachable"

    if risk >= 50:
        result = "⚠️ PHISHING WEBSITE"
        card_class = "danger"
    else:
        result = "✅ SAFE WEBSITE"
        card_class = "safe"

    return render_template(
        "index.html",
        result=result,
        url=url,
        risk=min(risk, 100),
        card_class=card_class,
        page_title=page_title
    )

if __name__ == '__main__':
    app.run(debug=True)
