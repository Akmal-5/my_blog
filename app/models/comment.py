from typing import TYPE_CHECKING
from app.db.base import Base
from sqlalchemy.orm import Mapped , mapped_column , relationship
from sqlalchemy import Text , ForeignKey

if TYPE_CHECKING :
    from app.models.user import User
    from app.models.post import Post

class Comment (Base) :
    
    __tablename__ = "comment"
    text : Mapped[str] = mapped_column(Text)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id" , ondelete="CASCADE"))
    post_id : Mapped[int] = mapped_column(ForeignKey("posts.id" , ondelete="CASCADE"))
    
    user : Mapped["User"] = relationship(
        back_populates="comments"
    )
    
    post : Mapped["Post"] = relationship(
        back_populates="comments"
    )
    
    
    def __repr__(self):
        return f"Comment(text = {self.text} , user_id = {self.user_id} , post_id = {self.post_id})"