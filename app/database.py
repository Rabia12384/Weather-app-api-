from sqlalchemy import Column,Integer,String,Float,DateTime,create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker,Session
from datetime import datetime
from pydantic import BaseModel
from typing import List

engine=create_engine("sqlite:///./weather.db",connect_args={"check_same_thread":False})
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base = declarative_base()



class WeatherHistory(Base):
    __tablename__="history"
    id=Column(Integer,primary_key=True,index=True)
    city=Column(String)
    temperature=Column(Float)
    humidity=Column(Integer)
    weather=Column(String)
    timestamp=Column(DateTime,default=datetime.utcnow)
    
# we have to create this table after creating model
Base.metadata.create_all(bind=engine)


#creating pydantic model of this WeatherHistory table
class WeatherHistoryResponse(BaseModel):
    id:int
    city:str
    temperature:float
    humidity:int
    weather:str
    timestamp:datetime
    class Config:
     from_attributes=True