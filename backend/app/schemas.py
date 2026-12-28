from pydantic import BaseModel, EmailStr, Field, field_validator


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=256)

    @field_validator('password')
    @classmethod
    def limit_password_bytes(cls, value: str) -> str:
        if len(value.encode('utf-8')) > 1024:
            raise ValueError('Password is too long')
        return value


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    model_config = {'from_attributes': True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class DocumentResponse(BaseModel):
    id: int
    filename: str
    model_config = {'from_attributes': True}


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

    @field_validator('question')
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('Question cannot be blank')
        return value


class Source(BaseModel):
    document_id: int
    filename: str
    page: int
    excerpt: str


class AnswerResponse(BaseModel):
    answer: str
    sources: list[Source]
