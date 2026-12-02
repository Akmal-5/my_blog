from typing import TYPE_CHECKING
from app.db.base import Base
from sqlalchemy.orm import Mapped , mapped_column , relationship
from sqlalchemy import String

if TYPE_CHECKING :
    from app.models.post import Post 
    from app.models.comment import Comment

class User (Base) :
    
    __tablename__ = "users"
    nickname : Mapped[str] = mapped_column(String(90) ,unique=True)
    email : Mapped[str] = mapped_column(String(100) , unique=True)
    password : Mapped[str] = mapped_column(String(100))
    
    posts : Mapped[list["Post"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    
    comments : Mapped[list["Comment"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True
        
    )
    
    def __repr__(self):
        return f"User(nickname = {self.nickname} , email = {self.email})"