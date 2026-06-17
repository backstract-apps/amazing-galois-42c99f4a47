from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class GardenCareTasks(BaseModel):
    garden_space_id: int
    plant_id: Optional[Union[int, float]]=None
    month: int
    task_type: str
    description: str
    is_completed: Optional[Union[int, float]]=None
    user_note: Optional[str]=None
    due_date_dt: Optional[Any]=None


class ReadGardenCareTasks(BaseModel):
    garden_space_id: int
    plant_id: Optional[Union[int, float]]=None
    month: int
    task_type: str
    description: str
    is_completed: Optional[Union[int, float]]=None
    user_note: Optional[str]=None
    due_date_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GardenJournalEntries(BaseModel):
    garden_space_id: int
    entry_type: str
    content: Optional[str]=None
    photo_url: Optional[str]=None
    tagged_plant_ids: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGardenJournalEntries(BaseModel):
    garden_space_id: int
    entry_type: str
    content: Optional[str]=None
    photo_url: Optional[str]=None
    tagged_plant_ids: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GardenLayoutItems(BaseModel):
    garden_space_id: int
    plant_palette_id: int
    x_position: int
    y_position: int
    placed_at_dt: Optional[Any]=None


class ReadGardenLayoutItems(BaseModel):
    garden_space_id: int
    plant_palette_id: int
    x_position: int
    y_position: int
    placed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GardenNurseryItems(BaseModel):
    garden_space_id: int
    plant_id: int
    quantity_needed: int
    is_purchased: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None


class ReadGardenNurseryItems(BaseModel):
    garden_space_id: int
    plant_id: int
    quantity_needed: int
    is_purchased: Optional[Union[int, float]]=None
    custom_note: Optional[str]=None
    class Config:
        from_attributes = True


class GardenPlantPalettes(BaseModel):
    garden_space_id: int
    plant_id: int
    quantity: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    added_at_dt: Optional[Any]=None


class ReadGardenPlantPalettes(BaseModel):
    garden_space_id: int
    plant_id: int
    quantity: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GardenSpaces(BaseModel):
    user_id: int
    name: str
    zone: str
    sun_level: str
    soil_type: str
    dimensions: str
    maintenance_level: str
    mood: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGardenSpaces(BaseModel):
    user_id: int
    name: str
    zone: str
    sun_level: str
    soil_type: str
    dimensions: str
    maintenance_level: str
    mood: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlantLibrary(BaseModel):
    common_name: str
    botanical_name: Optional[str]=None
    bloom_months: Optional[str]=None
    height_range: Optional[str]=None
    color_family: Optional[str]=None
    sun_requirement: Optional[str]=None
    water_needs: Optional[str]=None
    maintenance_level: Optional[str]=None
    mood_tags: Optional[str]=None
    illustration_url: Optional[str]=None
    care_notes: Optional[str]=None
    is_annual: Optional[Union[int, float]]=None


class ReadPlantLibrary(BaseModel):
    common_name: str
    botanical_name: Optional[str]=None
    bloom_months: Optional[str]=None
    height_range: Optional[str]=None
    color_family: Optional[str]=None
    sun_requirement: Optional[str]=None
    water_needs: Optional[str]=None
    maintenance_level: Optional[str]=None
    mood_tags: Optional[str]=None
    illustration_url: Optional[str]=None
    care_notes: Optional[str]=None
    is_annual: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostGardenNurseryItems(BaseModel):
    garden_space_id: int = Field(...)
    plant_id: int = Field(...)
    quantity_needed: int = Field(...)
    is_purchased: Optional[int]=None
    custom_note: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenNurseryItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    garden_space_id: int = Field(...)
    plant_id: int = Field(...)
    quantity_needed: int = Field(...)
    is_purchased: Optional[int]=None
    custom_note: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlantLibrary(BaseModel):
    common_name: str = Field(..., max_length=100)
    botanical_name: Optional[str]=None
    bloom_months: Optional[str]=None
    height_range: Optional[str]=None
    color_family: Optional[str]=None
    sun_requirement: Optional[str]=None
    water_needs: Optional[str]=None
    maintenance_level: Optional[str]=None
    mood_tags: Optional[str]=None
    illustration_url: Optional[str]=None
    care_notes: Optional[str]=None
    is_annual: Optional[int]=None

    class Config:
        from_attributes = True



class PutPlantLibraryId(BaseModel):
    id: str = Field(..., max_length=100)
    common_name: str = Field(..., max_length=100)
    botanical_name: Optional[str]=None
    bloom_months: Optional[str]=None
    height_range: Optional[str]=None
    color_family: Optional[str]=None
    sun_requirement: Optional[str]=None
    water_needs: Optional[str]=None
    maintenance_level: Optional[str]=None
    mood_tags: Optional[str]=None
    illustration_url: Optional[str]=None
    care_notes: Optional[str]=None
    is_annual: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostGardenJournalEntries(BaseModel):
    garden_space_id: int = Field(...)
    entry_type: str = Field(..., max_length=20)
    content: Optional[str]=None
    photo_url: Optional[str]=None
    tagged_plant_ids: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenJournalEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    garden_space_id: Union[int, float] = Field(...)
    entry_type: str = Field(..., max_length=20)
    content: Optional[str]=None
    photo_url: Optional[str]=None
    tagged_plant_ids: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGardenCareTasks(BaseModel):
    garden_space_id: Union[int, float] = Field(...)
    plant_id: Optional[Union[int, float]]=None
    month: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=50)
    description: str = Field(..., max_length=100)
    is_completed: Optional[Union[int, float]]=None
    user_note: Optional[str]=None
    due_date_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenCareTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    garden_space_id: Union[int, float] = Field(...)
    plant_id: Optional[Union[int, float]]=None
    month: Union[int, float] = Field(...)
    task_type: str = Field(..., max_length=50)
    description: str = Field(..., max_length=100)
    is_completed: Optional[Union[int, float]]=None
    user_note: Optional[str]=None
    due_date_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGardenPlantPalettes(BaseModel):
    garden_space_id: Union[int, float] = Field(...)
    plant_id: Union[int, float] = Field(...)
    quantity: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenPlantPalettesId(BaseModel):
    id: str = Field(..., max_length=100)
    garden_space_id: Union[int, float] = Field(...)
    plant_id: Union[int, float] = Field(...)
    quantity: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGardenLayoutItems(BaseModel):
    garden_space_id: Union[int, float] = Field(...)
    plant_palette_id: Union[int, float] = Field(...)
    x_position: Union[int, float] = Field(...)
    y_position: Union[int, float] = Field(...)
    placed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenLayoutItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    garden_space_id: Union[int, float] = Field(...)
    plant_palette_id: Union[int, float] = Field(...)
    x_position: Union[int, float] = Field(...)
    y_position: Union[int, float] = Field(...)
    placed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGardenSpaces(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    zone: str = Field(..., max_length=10)
    sun_level: str = Field(..., max_length=20)
    soil_type: str = Field(..., max_length=50)
    dimensions: str = Field(..., max_length=50)
    maintenance_level: str = Field(..., max_length=20)
    mood: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGardenSpacesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    zone: str = Field(..., max_length=10)
    sun_level: str = Field(..., max_length=20)
    soil_type: str = Field(..., max_length=50)
    dimensions: str = Field(..., max_length=50)
    maintenance_level: str = Field(..., max_length=20)
    mood: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGardenNurseryItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_nursery_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlantLibraryIdQueryParams(BaseModel):
    """Query parameter validation for get_plant_library_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlantLibraryIdQueryParams(BaseModel):
    """Query parameter validation for delete_plant_library_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGardenJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGardenCareTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_care_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenCareTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_care_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGardenPlantPalettesIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_plant_palettes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenPlantPalettesIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_plant_palettes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGardenLayoutItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_layout_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenLayoutItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_layout_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGardenSpacesIdQueryParams(BaseModel):
    """Query parameter validation for get_garden_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenSpacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_spaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGardenNurseryItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_garden_nursery_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
