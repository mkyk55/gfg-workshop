from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import Chunk, Document, User
from app.schemas import AnswerResponse, Credentials, DocumentResponse, QuestionRequest, TokenResponse, UserResponse
from app.security import create_token, current_user, passwords
from app.services.answer import answer_question
from app.services.documents import MAX_FILE_BYTES, extract_chunks


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title='Legal Case Assistant API', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=get_settings().allowed_origins, allow_credentials=False, allow_methods=['GET', 'POST'], allow_headers=['Authorization', 'Content-Type'])


@app.post('/api/auth/signup', response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(data: Credentials, db: Session = Depends(get_db)):
    email = str(data.email).lower()
    user = User(email=email, password_hash=passwords.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='An account with that email already exists.')
    db.refresh(user)
    return user


@app.post('/api/auth/signin', response_model=TokenResponse)
def signin(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == str(data.email).lower()))
    if user is None or not passwords.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid email or password.')
    return TokenResponse(access_token=create_token(user.id))


@app.get('/api/documents', response_model=list[DocumentResponse])
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Document).where(Document.owner_id == user.id).order_by(Document.id.desc())).all()


@app.post('/api/documents', response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        data = await file.read(MAX_FILE_BYTES + 1)
    finally:
        await file.close()
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail='PDF must be 10 MB or smaller.')
    parts = extract_chunks(data)
    filename = (file.filename or 'document.pdf').replace('\\', '/').split('/')[-1][:255] or 'document.pdf'
    document = Document(owner_id=user.id, filename=filename)
    db.add(document)
    db.flush()
    db.add_all([Chunk(document_id=document.id, page=page, text=text) for page, text in parts])
    db.commit()
    db.refresh(document)
    return document


@app.post('/api/questions', response_model=AnswerResponse)
def ask(data: QuestionRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return answer_question(db, user.id, data.question)
