from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi import Depends
from sqlalchemy.orm import Session

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./weather.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Weather(Base):
	__tablename__ = "weather"
	id = Column(Integer, primary_key=True, index=True)
	city = Column(String, index=True)
	temperature = Column(Float)
	description = Column(String)

Base.metadata.create_all(bind=engine)

# Pydantic schemas
class WeatherCreate(BaseModel):
	city: str
	temperature: float
	description: str

class WeatherRead(WeatherCreate):
	id: int

app = FastAPI()

# Dependency
def get_db():
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()

# CRUD Endpoints
@app.post("/weather/", response_model=WeatherRead)
def create_weather(weather: WeatherCreate, db: Session = Depends(get_db)):
    db_weather = Weather(**weather.dict())
    db.add(db_weather)
    db.commit()
    db.refresh(db_weather)
    return db_weather

@app.get("/weather/all", response_model=list[WeatherRead])
def read_all_weather(db: Session = Depends(get_db)):
    weathers = db.query(Weather).all()
    return weathers

@app.get("/weather/{weather_id}", response_model=WeatherRead)
def read_weather(weather_id: int,  db: Session = Depends(get_db)):
	weather = db.query(Weather).filter(Weather.id == weather_id).first()
	if weather is None:
		raise HTTPException(status_code=404, detail="Weather not found")
	return weather

@app.put("/weather/{weather_id}", response_model=WeatherRead)
def update_weather(weather_id: int, weather: WeatherCreate,  db: Session = Depends(get_db)):
	db_weather = db.query(Weather).filter(Weather.id == weather_id).first()
	if db_weather is None:
		raise HTTPException(status_code=404, detail="Weather not found")
	for key, value in weather.model_dump().items():
		setattr(db_weather, key, value)
	db.commit()
	db.refresh(db_weather)
	return db_weather

@app.delete("/weather/{weather_id}")
def delete_weather(weather_id: int,  db: Session = Depends(get_db)):
	db_weather = db.query(Weather).filter(Weather.id == weather_id).first()
	if db_weather is None:
		raise HTTPException(status_code=404, detail="Weather not found")
	db.delete(db_weather)
	db.commit()
	return {"ok": True}
