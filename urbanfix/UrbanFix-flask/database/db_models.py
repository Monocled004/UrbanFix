from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from database.connect import Base
from mongoengine import Document, StringField, ListField, IntField

class Profile(Base):
    __tablename__ = 'profile'

    id = Column(Integer, primary_key=True, autoincrement=True)
    mobile = Column(String(10), unique=True)
    email = Column(String(40), unique=True)
    password = Column(String(100), nullable=False)

class Employee(Base):
    __tablename__ = 'employee'

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(40), unique=True)
    password = Column(String(100),nullable=False)
    work_at = Column(Integer, ForeignKey('MNC.id'))
    department = Column(String(40), nullable=True)

    mnc = relationship('MNC', backref='employee')

class MNC(Base):
    __tablename__ = 'MNC'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(40))
    count = Column(Integer, default=1)
    pincode = Column(String(6))
    encode = Column(String(4))
    contact = Column(String(14))
    # count will always be +1 than actual number of complaints
    # encode will have the city/MNC codes, which will be used in complaint_id


# remove the foreign key referenceing from the table

class Complaint(Base):
    __tablename__ = 'complaints'

    complaint_id = Column(String(10), primary_key=True)
    user_id = Column(Integer, ForeignKey('profile.id'), nullable=False)  # Reference to Profile.id
    date = Column(Date, nullable=False)
    location_latitude = Column(Numeric(10,8), nullable=False)
    location_longitude = Column(Numeric(11,8), nullable=False)
    anonymous = Column(Boolean, default=True)
    resolved = Column(Boolean, default=False)
    votes = Column(Integer, default=1)
    department = Column(String(70))
    nearby_MNC = Column(String(6))

    # Optional: Relationship to access user info easily
    profile = relationship("Profile", backref="complaints")

class Admin(Base):
    __tablename__ = 'admin'

    email = Column(String(20), primary_key=True)
    password = Column(String(20), nullable = False)


''' MongoDB '''
class Mongo_Complaint(Document):
    complaint_id = StringField(primary_key=True, required=True)  # You provide this
    image_path = StringField()                                  # optional
    description = StringField(max_length=600)                   # optional
    category = StringField(required=True)
    predicted_category = ListField(StringField(), required=True)


class Votes(Document):
    complaint_id = StringField(primary_key=True, required=True)  # You provide this
    user_ids = ListField(IntField())                                 # list of user ids who voted
