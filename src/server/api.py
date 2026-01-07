from archive import Archive
from pathlib import Path
from datetime import datetime, timedelta
import jwt
from jwt.exceptions import PyJWTError
from pydantic import BaseModel
from pwdlib import PasswordHash
import send2trash


from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
USERNAME = os.getenv("USERNAME")
HASHED_PASSWORD = os.getenv("HASHED_PASSWORD")

db = {
    USERNAME: {
        "username": USERNAME,
        "hashed_password": HASHED_PASSWORD,
    }
}

if ACCESS_TOKEN_EXPIRE_MINUTES is None:
    raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES is not set")

if ALGORITHM is None:
    raise ValueError("SECRET_KEY is not set")
if isinstance(ACCESS_TOKEN_EXPIRE_MINUTES, str):
    ACCESS_TOKEN_EXPIRE_MINUTES = int(ACCESS_TOKEN_EXPIRE_MINUTES)

if SECRET_KEY is None:
    raise ValueError("SECRET_KEY is not set")

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class User(BaseModel):
    username: str


class UserInDB(User):
    hashed_password: str


def get_currennt_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except PyJWTError:
        raise credentials_exception
    user = get_user(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


short_lived_token = {}


def create_short_lived_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(seconds=1)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    global short_lived_token
    short_lived_token = data["sub"]
    return encoded_jwt


def check_short_lived_token(token: str):
    # check time expiration
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return True
    except PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)


def authenticate_user(db, username: str, password: str):
    user = get_user(db, username)
    if not user:
        return False

    if not verify_password(password, user.hashed_password):
        return False
    return user


@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/short_lived_token")
async def get_short_lived_token(token: str = Depends(oauth2_scheme)):
    access_token_expires = timedelta(minutes=1)
    # access_token_expires = timedelta(seconds=3)
    access_token = create_short_lived_token(
        data={"sub": token}, expires_delta=access_token_expires
    )
    return {"token": access_token}


@app.get("/list")
async def list(path: str | None = None, token: str = Depends(oauth2_scheme)):
    archive = Archive(path)
    return archive.list()


@app.get("/parent")
async def parent(path: str | None = None, token: str = Depends(oauth2_scheme)):
    archive = Archive(path)
    return archive.parent()


@app.get("/file")
async def file(path: Path, token: str = Depends(check_short_lived_token)):
    match path.suffix:
        case ".jpg" | ".jpeg" | ".png" | ".gif":
            return FileResponse(path)
        case ".mp3" | ".wav":
            return FileResponse(path)
        case ".mp4" | ".mkv":
            return FileResponse(path)
        case _:
            return None
        # case _:
        #     return StreamingResponse(
        #         BytesIO(path.read_bytes()), media_type="application/octet-stream"
        #     )


@app.delete("/file")
async def delete_file(path: Path, token: str = Depends(oauth2_scheme)):
    if path.exists():
        send2trash.send2trash(path)
    else:
        raise HTTPException(status_code=404, detail="File not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
