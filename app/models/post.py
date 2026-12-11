from typing import TYPE_CHECKING
from app.db.base import Base
from sqlalchemy.orm import Mapped , mapped_column , relationship
from sqlalchemy import String , Text , ForeignKey

if TYPE_CHECKING :
    from app.models.user import User
    from app.models.comment import Comment


class Post (Base) :
    __tablename__ = "posts"
    title : Mapped[str] = mapped_column(String(70))
    content : Mapped[str] = mapped_column(Text)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id" , ondelete="CASCADE"))
    image_path : Mapped[str] = mapped_column(String(255) , nullable=True)
    
    user : Mapped["User"] = relationship(
        back_populates="posts"
    )
    
    comments : Mapped[list["Comment"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
    
    def __repr__(self):
        return f"Post (title = {self.title} , content = {self.content} , user_id = {self.user_id})"