# db.py
from sqlalchemy import create_engine, Column, Integer, String, DATE, TIME
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel
from fastapi import FastAPI, Depends, HTTPException
from datetime import date, time

DATABASE_URL = "mysql+pymysql://root:1234@localhost:3306/bookapplication"
app = FastAPI()

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=True)
Base = declarative_base()

class IdentityBase(Base):
    __abstract__ = True
    id = Column(Integer, primary_key = True)
    
class User(IdentityBase):
    __tablename__ = 'users'
    name = Column(String(50))
    email = Column(String(100), unique=True)
    number = Column(String(50))

class Bus(IdentityBase):
    __tablename__ = 'buses'
    # id = Column(Integer, primary_key=True)
    bus_number = Column(String(50))
    boarding = Column(String(50))
    destination = Column(String(50))

class reservations(IdentityBase):
    __tablename__ = 'reservations'
    route_num = Column(Integer)
    date = Column(DATE)
    time = Column(TIME)

Base.metadata.create_all(engine)

class Userschema(BaseModel):
    id: int
    name: str
    email: str
    number: str

class Busschema(BaseModel):
    id: int
    bus_id: int
    bus_number: str
    boarding: str
    destination: str

class ReservationSchema(BaseModel):
    reser_id: int
    route_num: int
    date: str
    time: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/users")
def create_user(user: Userschema, db: Session = Depends(get_db)):
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/buses")
def create_bus(bus: Busschema, db: Session = Depends(get_db)):
    db_bus = Bus(**bus.dict())
    db.add(db_bus)
    db.commit()
    db.refresh(db_bus)
    return db_bus

@app.post('/reservations')
def create_reservation(reservation: ReservationSchema, db: Session = Depends(get_db)):
    db_reservation = reservations(**reservation.dict())
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation

@app.get('/users')
def get_user(db: Session = Depends(get_db)):
    return db.query(User).all()

@app.get('/buses')
def get_bus(db: Session = Depends(get_db)):
    return db.query(Bus).all()

@app.get('/reservations')
def get_reservation(db: Session = Depends(get_db)):
    return db.query(reservations).all()

@app.get('/reservations/{user_id}')
def get_reservation(user_id : int, db: Session = Depends(get_db)):
    all_reservations = db.query(reservations).filter(reservations.id == user_id).all()
    if not all_reservations:
        raise HTTPException(status_code=404, detail=f"Reservations for user ID {user_id} not found")
    return all_reservations

@app.get('buses/{reser_id}')
def get_bus(reser_id:int, db: Session = Depends(get_db)):
    try:
        bus_details = (db.query(Bus, reservations).join(reservations, Bus.id == reservations.bus_id).filter(Bus.id == reser_id).all())
        # bus_details = db.query(Bus,reservations).filter(Bus.id == reser_id and reservations.id == reser_id).all()

        if not bus_details:
            raise HTTPException(status_code=404, detail=f"Reservations for user ID {reser_id} not found")
        
        return bus_details
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

    finally:
        db.close()

@app.get('/buses/{reser_id}')
def get_bus(reser_id: int, db: Session = Depends(get_db)):
    try:
        reservation = db.query(reservations).filter(reser_id == reser_id).first()
        if not reservation:
            raise HTTPException(status_code=404, detail="No reservations found for this user ID")
        return reservation

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

    finally:
        db.close()

from pydantic import BaseModel
from datetime import date

class ReservationBase(BaseModel):
    name: str
    email: str
    date: date

class ReservationOut(ReservationBase):
    id: int
    model_config = {
        'from_attributes': True
    }

@app.get('/reservations/{user_id}')
def total_reservations(user_id: int, db: Session = Depends(get_db)):
    try:
        all_reservations = db.query(reservations).filter(reservations.id == user_id).all()
        if not all_reservations:
            raise HTTPException(status_code=404, detail="No reservations found for this user ID")
        return all_reservations

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

    finally:
        db.close()

@app.get('/reservations-dd/{date}')
def reservations_date(date: date, db: Session = Depends(get_db)):
    try:
        reservation_date = db.query(reservations).filter(reservations.date == date).all()
        if not reservation_date:
            raise HTTPException(status_code=404, detail="No reservations found for this user ID")
        return reservation_date
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

    finally:
        db.close()

@app.get('/reservations-range/')
def get_reservations_between_dates(start_date: date,end_date: date,db: Session = Depends(get_db)):
    try:
        results = db.query(reservations).filter(reservations.date >= start_date,reservations.date <= end_date).all()

        if not results:
                raise HTTPException(status_code=404, detail="No reservations found for this user ID")
        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

    finally:
        db.close()

import uvicorn

if __name__ == "__main__":
    uvicorn.run("db:app", host="127.0.0.1", port=8000, reload=True)