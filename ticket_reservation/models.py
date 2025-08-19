from sqlalchemy import Column, Integer, String, ForeignKey, Date, Time
from sqlalchemy.orm import relationship
from database import Base  # Declarative base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)

    reservations = relationship("Reservation", back_populates="user")

class Bus(Base):
    __tablename__ = 'buses'
    id = Column(Integer, primary_key=True)
    bus_number = Column(String, nullable=False)
    boarding = Column(String, nullable=False)
    destination = Column(String, nullable=False)

    reservations = relationship("Reservation", back_populates="bus")

class Reservation(Base):
    __tablename__ = 'reservations'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    bus_id = Column(Integer, ForeignKey('buses.id'), nullable=False)
    date = Column(Date, nullable=False)
    time = Column(Time, nullable=False)

    user = relationship("User", back_populates="reservations")
    bus = relationship("Bus", back_populates="reservations")