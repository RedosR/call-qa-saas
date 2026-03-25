from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Comment, User


class CommentService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_comment(self, call_id: str, author: User, text: str) -> dict:
        comment = Comment(call_id=call_id, author_id=author.id, text=text)
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return {
            "id": str(comment.id),
            "text": comment.text,
            "author_name": author.full_name,
            "created_at": comment.created_at,
        }

    def list_comments(self, call_id: str) -> list[dict]:
        comments = self.db.execute(select(Comment).where(Comment.call_id == call_id).order_by(Comment.created_at.desc())).scalars().all()
        return [
            {
                "id": str(c.id),
                "text": c.text,
                "author_name": c.author.full_name if c.author else "Сотрудник",
                "created_at": c.created_at,
            }
            for c in comments
        ]
