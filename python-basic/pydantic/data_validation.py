from pydantic import BaseModel, EmailStr, field_validator,model_validator, PositiveInt, Field, ValidationError, BeforeValidator, AfterValidator, ConfigDict, AliasGenerator
from typing import Dict, List, Union,  Optional, Annotated, Any
from datetime import datetime


class User(BaseModel):
    name: str
    age: int
    email: EmailStr

    @field_validator('age')
    @classmethod
    def check_age(cls, value):
        if value < 18:
            raise ValueError('Age must be at least 18')
        return value


print(User(name="John", age=30, email="sanket.patil@vit.edu").check_age(26))


## 1. Core idea: "type dict with superpowers"

class UserB(BaseModel):
    id: int
    name: str = "Anonymous"
    signup_ts: datetime | None = None
    tastes: Dict[str, PositiveInt]


data = {
    "id": "1",  # coerced to int
    "signup_ts": "2024-01-01T10:00:00Z",
    "tastes": {b"coffee": "3"},  # key: bytes → str, value: str -> PositiveInt
}

user = UserB.model_validate(data)
print(user)
print(user.model_dump())

## 2. Input shapes: Python, JSON, ORM objects

#Same model, different input sources; Pydantic gives you a different method for each.
"""

1. Python objects (dicts, other models, ORM, etc.)

user = User.model_validate(python_data)  # dict, another model, ORM, etc.

2. JSON string / bytes

json_bytes = b'{"id": 1, "tastes": {"tea": 2}}'
user = User.model_validate_json(json_bytes)

3. ORM / attribute-based objects

class UserDB:
    def __init__(self, id, name, tastes):
        self.id = id
        self.name = name
        self.tastes = tastes


class UserOut(BaseModel):
    id: int
    name: str
    tastes: Dict[str, PositiveInt]

    model_config = {"from_attributes": True}  # v2+ style


db_user = UserDB(1, "Alice", {"coffee": 2})
user_out = UserOut.model_validate(db_user)


Here from_attributes=True tells Pydantic “read obj.field instead of expecting a dict.”
"""

# 3. Controlling output: model_dump and friends

user_dict = user.model_dump()                   # default, Python types
user_dict_public = user.model_dump(exclude={"tastes"})
user_json_ready = user.model_dump(mode="json")  # e.g. datetime → ISO string


# 4. Field constraints and types (very common)

from pydantic import BaseModel, Field, EmailStr, conint

class Product(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    price:  Annotated[int, Field(strict=True, gt=0)]  # price > 0
    rating: int | None = Field(default=None, ge=1, le=5)
    seller_email: EmailStr


## 5. Custom validation logic

# 5.1 Field-level validator

class Signup(BaseModel):
    username: str
    password: str

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("password too short")
        if v.isdigit():
            raise ValueError("password must not be only digits")
        return v


# Model validator
class DateRange(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def check_order(self):
        if self.end < self.start:
            raise ValueError("end must be after start")
        return self


# 5.2 Cross-field validation (model validator)
class Item(BaseModel):
    id: int
    name: str
    price: int

class Order(BaseModel):
    id: int
    items: List[Item]
    total: int

    @model_validator(mode="after")
    def compute_total(self):
        expected = sum(item.price for item in self.items)
        if self.total != expected:
            raise ValueError("total does not match sum of items")
        return self


payload = {
    "id": 1,
    "items": [{"id": 1, "name": "Book", "price": 10}],
    "total": 10,
}

order = Order.model_validate(payload)

class MySecondModel(BaseModel):
    first_name: str
    middle_name: Union[str, None] # This means the parameter doesn't have to be sent
    title: Optional[str] # this means the parameter should be sent, but can be None
    last_name: str

class DefaultsModel(BaseModel):
    first_name: str = "jane"
    middle_names: list = Field(default_factory=list) # different instance for different objects
    last_name: str = "doe"


# Field Validation

def stamp2date(value):
    if not isinstance(value, float):
        raise ValidationError("incoming date must be a timestamp")
    try:
        res = datetime.fromtimestamp(value)
    except ValueError:
        raise ValidationError("Time stamp appears to be invalid")
    return res

def one_year(value):
    if value < datetime.today() - datetime.timedelta(days=365):
        raise ValidationError("the date must be less than a year old")
    return value
  
class DateModel(BaseModel):
    dob: Annotated[Annotated[datetime , BeforeValidator(stamp2date), AfterValidator(one_year)] | None, Field(default=None)] 



## Model Validation

class AllOptionalAfterModel(BaseModel):
    param1: Union[str, None] = None
    param2: Union[str, None] = None
    param3: Union[str, None] = None
    
    @model_validator(mode="after")
    def there_must_be_one(self):
        if not (self.param1 or self.param2 or self.param3):
            raise ValidationError("One parameter must be specified")
        return self

class AllOptionalBeforeModel(BaseModel):
    param1: Union[str, None] = None
    param2: Union[str, None] = None
    param3: Union[str, None] = None
    
    @model_validator(mode="before")
    @classmethod
    def there_must_be_one(cls, data: Any):
        if not (data["param1"] or data["param2"] or data["param3"]):
            raise ValidationError("One parameter must be specified")
        return data

class AllOptionalAfterModel(BaseModel):
    param1: Union[str, None] = None
    param2: Union[str, None] = None
    param3: Union[str, None] = None
    
    @model_validator(mode="after")
    @classmethod
    def there_must_be_one(cls, data: Any):
        if not (data["param1"] or data["param2"] or data["param3"]):
            raise ValidationError("One parameter must be specified")
        return data

    

class Tree(BaseModel):
    model_config = ConfigDict(
        alias_generator= AliasGenerator(
            validation_alias= lambda field_name: field_name.upper(),
            serialization_alias= lambda field_name: field_name.title()
        )
    )

    age: int
    height: float
    kind: str

t = Tree.model_validate({'AGE': 12, 'HEIGHT': 1.2, 'KIND': 'oak'})
print(t.model_dump(by_alias=True))