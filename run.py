import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    # Port 5000 is often taken by macOS AirPlay (returns HTTP 403 in the browser).
    port = int(os.environ.get("PORT", 8080))
    url = f"http://127.0.0.1:{port}"
    print(f"\n  ProblemForge running at {url}\n")
    app.run(debug=True, host="127.0.0.1", port=port)
