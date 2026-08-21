import uuid
from typing import List
from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="Social Platform API", version="1.0.0")

class PostCreate(BaseModel):
    author: str
    content: str

class PostResponse(BaseModel):
    id: str
    author: str
    content: str
    likes: int

posts_db = []

@app.get("/health")
def health():
    return {"status": "Healthy", "service": "Social Platform Backend API"}

@app.get("/api/v1/posts", response_model=List[PostResponse])
def get_posts():
    return posts_db

@app.post("/api/v1/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate):
    p = {"id": str(uuid.uuid4()), "author": post.author, "content": post.content, "likes": 0}
    posts_db.append(p)
    return p
