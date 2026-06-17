from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class GardenCareTasks(Base):
    __tablename__ = "garden_care_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    garden_space_id = Column(Integer)
    plant_id = Column(Integer, nullable=True)
    month = Column(Integer)
    task_type = Column(String)
    description = Column(String)
    is_completed = Column(Integer, nullable=True)
    user_note = Column(String, nullable=True)
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GardenJournalEntries(Base):
    __tablename__ = "garden_journal_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    garden_space_id = Column(Integer)
    entry_type = Column(String)
    content = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    tagged_plant_ids = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GardenLayoutItems(Base):
    __tablename__ = "garden_layout_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    garden_space_id = Column(Integer)
    plant_palette_id = Column(Integer)
    x_position = Column(Integer)
    y_position = Column(Integer)
    placed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GardenNurseryItems(Base):
    __tablename__ = "garden_nursery_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    garden_space_id = Column(Integer)
    plant_id = Column(Integer)
    quantity_needed = Column(Integer)
    is_purchased = Column(Integer, nullable=True)
    custom_note = Column(String, nullable=True)


class GardenPlantPalettes(Base):
    __tablename__ = "garden_plant_palettes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    garden_space_id = Column(Integer)
    plant_id = Column(Integer)
    quantity = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GardenSpaces(Base):
    __tablename__ = "garden_spaces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    zone = Column(String)
    sun_level = Column(String)
    soil_type = Column(String)
    dimensions = Column(String)
    maintenance_level = Column(String)
    mood = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlantLibrary(Base):
    __tablename__ = "plant_library"

    id = Column(Integer, primary_key=True, autoincrement=True)
    common_name = Column(String)
    botanical_name = Column(String, nullable=True)
    bloom_months = Column(String, nullable=True)
    height_range = Column(String, nullable=True)
    color_family = Column(String, nullable=True)
    sun_requirement = Column(String, nullable=True)
    water_needs = Column(String, nullable=True)
    maintenance_level = Column(String, nullable=True)
    mood_tags = Column(String, nullable=True)
    illustration_url = Column(String, nullable=True)
    care_notes = Column(String, nullable=True)
    is_annual = Column(Integer, nullable=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


