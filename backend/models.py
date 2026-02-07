from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine("sqlite:///finance.db", echo=True)
Base = declarative_base()

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True)
    filename = Column(String)
    prediction = Column(Float)
    alert = Column(String)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
