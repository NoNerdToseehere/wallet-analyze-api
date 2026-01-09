import uvicorn

if __name__ == "__main__":
    # Run with: python main.py
    uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True)
