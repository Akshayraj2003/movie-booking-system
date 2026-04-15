from fastapi import FastAPI, Depends, HTTPException, Response, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String, Date
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel
from datetime import date

# ==============================
# DATABASE CONNECTION
# ==============================

DATABASE_URL = "mysql+pymysql://root:new_password@localhost:3306/movie_booking"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# ==============================
# DATABASE TABLE
# ==============================

class Booking(Base):

    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    movie_name = Column(String(100))
    user_name = Column(String(100))
    seats = Column(Integer)
    show_time = Column(String(50))
    booking_date = Column(Date)
    status = Column(String(20))


Base.metadata.create_all(bind=engine)

# ==============================
# PYDANTIC MODELS
# ==============================

class BookingCreate(BaseModel):
    movie_name: str
    user_name: str
    seats: int
    show_time: str
    booking_date: date
    status: str


class BookingResponse(BookingCreate):
    id: int

    class Config:
        from_attributes = True

# ==============================
# FASTAPI APP
# ==============================

app = FastAPI(title="Movie Ticket Booking System")

templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

# ==============================
# DATABASE SESSION
# ==============================

def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

# ==============================
# HOME PAGE
# ==============================

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request,
        "index.html",
        {"request": request}
    )

@app.get("/favicon.ico")
def favicon():
    return Response(status_code=204)

# ==============================
# CREATE BOOKING
# ==============================

@app.post("/bookings", response_model=BookingResponse)

def create_booking(
    booking: BookingCreate,
    db: Session = Depends(get_db)
):

    new_booking = Booking(**booking.dict())

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking

# ==============================
# GET ALL BOOKINGS
# ==============================

@app.get("/bookings", response_model=list[BookingResponse])

def get_bookings(db: Session = Depends(get_db)):

    bookings = db.query(Booking).all()

    return bookings

# ==============================
# GET SINGLE BOOKING
# ==============================

@app.get("/bookings/{booking_id}", response_model=BookingResponse)

def get_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking

# ==============================
# CANCEL BOOKING
# ==============================

@app.put("/bookings/cancel/{booking_id}")

def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    booking.status = "Cancelled"

    db.commit()

    return {"message": "Booking cancelled successfully"}

# ==============================
# DELETE BOOKING
# ==============================

@app.delete("/bookings/{booking_id}")

def delete_booking(
    booking_id: int,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    db.delete(booking)
    db.commit()

    return {"message": "Booking deleted successfully"}