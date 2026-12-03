
from pydantic import BaseModel, Field


class StudentInput(BaseModel):

    # Demographic information
    school: str
    sex: str
    age: int = Field(ge=15, le=22)
    address: str
    famsize: str
    Pstatus: str

    # Parent information
    Medu: int = Field(ge=0, le=4)
    Fedu: int = Field(ge=0, le=4)
    Mjob: str
    Fjob: str

    # Academic and personal information
    reason: str
    guardian: str
    traveltime: int = Field(ge=1, le=4)
    studytime: int = Field(ge=1, le=4)
    failures: int = Field(ge=0, le=4)

    # Support and activities
    schoolsup: str
    famsup: str
    paid: str
    activities: str
    nursery: str
    higher: str
    internet: str
    romantic: str

    # Lifestyle information
    famrel: int = Field(ge=1, le=5)
    freetime: int = Field(ge=1, le=5)
    goout: int = Field(ge=1, le=5)
    Dalc: int = Field(ge=1, le=5)
    Walc: int = Field(ge=1, le=5)
    health: int = Field(ge=1, le=5)
    absences: int = Field(ge=0)
