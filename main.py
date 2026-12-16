from pathlib import Path
from io import BytesIO
from uuid import uuid4

from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, inspect
from sqlalchemy.orm import declarative_base, sessionmaker
from PIL import Image, UnidentifiedImageError

from services.redis_service import check_connection, increment_visits, get_visits

BASE_DIR = Path(__file__).resolve().parent
UPLOADS = BASE_DIR / "uploads"
UPLOADS.mkdir(exist_ok=True)

app = FastAPI()
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


# Модели Pydantic
class Item(BaseModel):
    name: str
    description: str


class ItemOut(Item):
    model_config = ConfigDict(from_attributes=True)
    id: int


class User(BaseModel):
    name: str
    items: list[ItemOut]


# База данных SQLite
engine = create_engine(f"sqlite:///{BASE_DIR / 'items.db'}")
Session = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class DBItem(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)


first_run = not inspect(engine).has_table("items")
Base.metadata.create_all(engine)

# Начальные данные
if first_run:
    with Session() as db:
        db.add_all([
            DBItem(name="Ноутбук", description="Для учёбы"),
            DBItem(name="Мышь", description="Компьютерная мышь"),
            DBItem(name="Наушники", description="Для музыки")
        ])
        db.commit()


@app.get("/items/", response_model=list[ItemOut])
def get_items():
    with Session() as db:
        return db.query(DBItem).all()


@app.get("/items/{item_id}", response_model=ItemOut)
def get_item(item_id: int):
    with Session() as db:
        item = db.get(DBItem, item_id)
        if item is None:
            raise HTTPException(404, "Предмет не найден")
        return item


@app.post("/items/", response_model=ItemOut, status_code=201)
def create_item(item: Item):
    with Session() as db:
        new_item = DBItem(name=item.name, description=item.description)
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item


@app.put("/items/{item_id}", response_model=ItemOut)
def update_item(item_id: int, data: Item):
    with Session() as db:
        item = db.get(DBItem, item_id)
        if item is None:
            raise HTTPException(404, "Предмет не найден")
        item.name = data.name
        item.description = data.description
        db.commit()
        return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with Session() as db:
        item = db.get(DBItem, item_id)
        if item is None:
            raise HTTPException(404, "Предмет не найден")
        db.delete(item)
        db.commit()
        return {"message": "Предмет удалён"}


def show_page(request: Request, message="", status_code=200):
    items = [ItemOut.model_validate(item) for item in get_items()]
    user = User(name="Алексей", items=items)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "user": user,
            "message": message,
            "redis_connected": check_connection(),
            "visits": get_visits()
        },
        status_code=status_code
    )


@app.get("/")
def home(request: Request):
    increment_visits()
    return show_page(request)


@app.post("/upload/")
async def upload(request: Request, file: UploadFile = File(...)):
    data = await file.read(5 * 1024 * 1024 + 1)
    await file.close()

    if len(data) > 5 * 1024 * 1024:
        return show_page(request, "Файл больше 5 МБ", 400)

    try:
        with Image.open(BytesIO(data)) as image:
            image_format = image.format
            image.verify()
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        SyntaxError,
        Image.DecompressionBombError
    ):
        return show_page(request, "Выберите изображение PNG или JPG", 400)

    if image_format not in ("PNG", "JPEG"):
        return show_page(request, "Разрешены только PNG и JPG", 400)

    extension = ".png" if image_format == "PNG" else ".jpg"
    filename = uuid4().hex + extension
    (UPLOADS / filename).write_bytes(data)

    return show_page(request, f"Файл загружен: {filename}")
