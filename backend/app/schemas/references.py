from pydantic import BaseModel, ConfigDict


class ReferenceBase(BaseModel):
    name: str


class DepartmentCreate(ReferenceBase):
    code: str | None = None


class DepartmentRead(DepartmentCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class WorkFrontCreate(ReferenceBase):
    department_id: int | None = None


class WorkFrontRead(WorkFrontCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class WagonTypeCreate(ReferenceBase):
    code: str | None = None


class WagonTypeRead(WagonTypeCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class DelayReasonCreate(ReferenceBase):
    category: str | None = None


class DelayReasonRead(DelayReasonCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    full_name: str
    role: str = "dispatcher"
    department_id: int | None = None


class UserRead(UserCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)