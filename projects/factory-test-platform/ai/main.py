from fastapi import FastAPI

app = FastAPI(title="AI Factory Demo Service", version="1.0.0")

@app.get("/healthz")
def health_check():
    return {"status": "healthy", "service": "AI Factory FastAPI Service"}
