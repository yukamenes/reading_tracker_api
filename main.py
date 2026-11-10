from fastapi import FastAPI

app = FastAPI(title = "READING TRACKER API")

@app.get("/")
def index():
    return {"message": "READING TRACKER API"}

@app.get("/health")
def health():
    return {"status": "healthy"}
