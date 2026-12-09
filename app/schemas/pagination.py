from pydantic import BaseModel , Field

class PaginationParams (BaseModel) :
    page : int = Field(default=1 , ge=1)
    size : int = Field(default=5 , ge=1 , le=50)
    
    @property
    def offset (self):
        return (self.page - 1) * self.size
