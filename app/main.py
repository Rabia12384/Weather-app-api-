from fastapi import FastAPI,HTTPException,Depends
import requests
import os
from app.database import WeatherHistory,SessionLocal,WeatherHistoryResponse,Base,engine
from typing import List
from sqlalchemy.orm import Session


app=FastAPI(title="Weather APP API")
APP_KEY="48f6bf016c8d251c276af45f6acab9da"
BASE_URL="http://api.openweathermap.org/data/2.5/weather"

@app.get("/")
def home():
    return "weather API is running"

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/weather/", response_model=WeatherHistoryResponse)
def get_weather(city: str, db: Session = Depends(get_db)):
    params = {
        "q": city,
        "appid": APP_KEY,
        "units": "metric"
    }

    response = requests.get(BASE_URL, params=params)
    if response.status_code != 200:
        raise HTTPException(status_code=404, detail="City not found")

    data = response.json()

    record = WeatherHistory(
        city=data["name"],
        temperature=data["main"]["temp"],
        humidity=data["main"]["humidity"],
        weather=data["weather"][0]["description"]
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record

#weather by country
@app.get("/weather/country/", response_model=WeatherHistoryResponse)
def weather_by_country(city: str, country: str, db: Session = Depends(get_db)):
    params={
        "q":f"{city},{country}",
        "appid":APP_KEY,
        "units":"metric"

    }
    response=requests.get(BASE_URL,params=params)
    if response.status_code!=200:
        raise HTTPException(status_code=404,detail="City not found")
    data=response.json()
    record=WeatherHistory(
        city=data["name"],
        temperature=data["main"]["temp"],
        humidity=data["main"]["humidity"],
        weather=data["weather"][0]["description"]

    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record



@app.get("/history/",response_model=List[WeatherHistoryResponse])
def get_history(city:str=None,from_date:int=None,to_date:int=None,skip:int=0,limit:int=10,db:Session=Depends(get_db)):
    query=db.query(WeatherHistory)
    if city:
        query=query.filter(WeatherHistory.city.ilike(f"%{city}%")) 
    if from_date:
        query=query.filter(WeatherHistory.timestamp>=from_date)
    if to_date:
        query=query.filter(WeatherHistory.timestamp<=to_date)
    return query.offset(skip).limit(limit).all()

@app.delete("/history/{record_id}")
def delete_history(record_id:int,db:Session=Depends(get_db)):
    record=db.query(WeatherHistory).filter(WeatherHistory.id==record_id).first()
    if not record:
        raise HTTPException(status_code=404,detail="Record not found")
    db.delete(record)
    db.commit()
    return{"message":"Record deleted successfully"}