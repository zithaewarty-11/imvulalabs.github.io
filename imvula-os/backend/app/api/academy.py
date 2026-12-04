import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.deps import get_current_user
from app.models.academy import TrainingModule, TrainingQuestion, TrainingProgress
from app.models.user import User
from app.schemas.academy import (
    ModuleListOut, ModuleDetailOut, QuestionOut, QuizSubmit,
    ProgressOut, OrgAcademyStats,
)
from app.services.academy_seed import SEED

router = APIRouter(prefix="/academy", tags=["academy"])


def _seed_if_empty(db: Session):
    if db.query(TrainingModule).first():
        return
    for m in SEED:
        module = TrainingModule(
            slug=m["slug"], title=m["title"], description=m["description"],
            content=m["content"], category=m["category"], difficulty=m["difficulty"],
            estimated_minutes=m["estimated_minutes"], order_index=m["order_index"],
        )
        db.add(module)
        db.flush()
        for q in m["questions"]:
            db.add(TrainingQuestion(
                module_id=module.id, question=q[0],
                option_a=q[1], option_b=q[2], option_c=q[3], option_d=q[4],
                correct=q[5], explanation=q[6],
            ))
    db.commit()


@router.get("/modules", response_model=list[ModuleListOut])
def list_modules(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _seed_if_empty(db)
    return db.query(TrainingModule).order_by(TrainingModule.order_index).all()


@router.get("/modules/{slug}", response_model=ModuleDetailOut)
def get_module(slug: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _seed_if_empty(db)
    m = db.query(TrainingModule).filter(TrainingModule.slug == slug).first()
    if not m:
        raise HTTPException(status_code=404, detail="Module not found")
    questions = db.query(TrainingQuestion).filter(TrainingQuestion.module_id == m.id).all()
    return ModuleDetailOut(
        id=m.id, slug=m.slug, title=m.title, description=m.description,
        content=m.content, category=m.category, difficulty=m.difficulty,
        estimated_minutes=m.estimated_minutes, order_index=m.order_index,
        questions=[QuestionOut(id=q.id, question=q.question, option_a=q.option_a,
                                option_b=q.option_b, option_c=q.option_c, option_d=q.option_d)
                    for q in questions],
    )


@router.post("/modules/{slug}/submit")
def submit_quiz(slug: str, body: QuizSubmit, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _seed_if_empty(db)
    m = db.query(TrainingModule).filter(TrainingModule.slug == slug).first()
    if not m:
        raise HTTPException(status_code=404, detail="Module not found")

    questions = {q.id: q for q in db.query(TrainingQuestion).filter(TrainingQuestion.module_id == m.id).all()}
    correct_count = 0
    total = len(questions)
    details = []

    for ans in body.answers:
        q = questions.get(ans.question_id)
        if not q:
            continue
        is_correct = ans.answer.lower() == q.correct
        if is_correct:
            correct_count += 1
        details.append({
            "question_id": q.id,
            "correct_answer": q.correct,
            "your_answer": ans.answer.lower(),
            "is_correct": is_correct,
            "explanation": q.explanation,
        })

    pct = round((correct_count / total) * 100) if total else 0
    passed = pct >= 80

    prog = db.query(TrainingProgress).filter(
        TrainingProgress.org_id == user.org_id,
        TrainingProgress.user_id == user.id,
        TrainingProgress.module_id == m.id,
    ).first()
    if not prog:
        prog = TrainingProgress(org_id=user.org_id, user_id=user.id, module_id=m.id)
        db.add(prog)

    prog.score = pct
    if passed:
        prog.status = "completed"
        prog.completed_at = datetime.utcnow()
        if not prog.certificate_id:
            prog.certificate_id = "IMV-CERT-" + secrets.token_hex(4).upper()
    else:
        prog.status = "in_progress"
    db.commit()
    db.refresh(prog)

    return {
        "score": correct_count, "total": total, "percentage": pct, "passed": passed,
        "certificate_id": prog.certificate_id, "details": details,
    }


@router.get("/progress", response_model=list[ProgressOut])
def get_progress(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(TrainingProgress).filter(
        TrainingProgress.org_id == user.org_id,
        TrainingProgress.user_id == user.id,
    ).all()


@router.get("/stats", response_model=OrgAcademyStats)
def get_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _seed_if_empty(db)
    total_modules = db.query(TrainingModule).count()
    total_users = db.query(User).filter(User.org_id == user.org_id).count()
    completions = db.query(TrainingProgress).filter(
        TrainingProgress.org_id == user.org_id,
        TrainingProgress.status == "completed",
    ).count()
    avg = db.query(func.avg(TrainingProgress.score)).filter(
        TrainingProgress.org_id == user.org_id,
        TrainingProgress.status == "completed",
    ).scalar()
    return OrgAcademyStats(
        total_modules=total_modules, total_users=total_users,
        total_completions=completions, avg_score=int(avg or 0),
    )
