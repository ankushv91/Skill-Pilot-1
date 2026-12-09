import logging

from fastapi import BackgroundTasks, Depends, FastAPI
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import User
from app.schemas import UserRegistration


logger = logging.getLogger(__name__)
app = FastAPI(title="Starter API")

Base.metadata.create_all(bind=engine)


def send_welcome_email(email: str, name: str) -> None:
    logger.info("Simulated welcome email sent to %s for %s", email, name)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Hello, world!"}


@app.post("/register", status_code=201)
def register_user(
    registration: UserRegistration,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> dict[str, int | str]:
    user = User(name=registration.name, email=str(registration.email))
    db.add(user)
    db.commit()
    db.refresh(user)

    background_tasks.add_task(send_welcome_email, user.email, user.name)
    return {"id": user.id, "name": user.name, "email": user.email}
