from datetime import datetime
from pydantic import BaseModel


class ModuleListOut(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    category: str
    difficulty: str
    estimated_minutes: int
    order_index: int
    model_config = {"from_attributes": True}


class QuestionOut(BaseModel):
    id: int
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str


class ModuleDetailOut(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    content: str
    category: str
    difficulty: str
    estimated_minutes: int
    order_index: int
    questions: list[QuestionOut]
    model_config = {"from_attributes": True}


class QuizAnswer(BaseModel):
    question_id: int
    answer: str


class QuizSubmit(BaseModel):
    answers: list[QuizAnswer]


class ProgressOut(BaseModel):
    module_id: int
    status: str
    score: int
    certificate_id: str
    completed_at: datetime | None
    model_config = {"from_attributes": True}


class OrgAcademyStats(BaseModel):
    total_modules: int
    total_users: int
    total_completions: int
    avg_score: int
