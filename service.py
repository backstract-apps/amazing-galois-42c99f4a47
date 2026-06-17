from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """uOBhZS6bBEfNe-Ex_bsYE3DrZoUbV9gn-89mklhMsl4=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_garden_care_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenCareTasks)

    garden_care_tasks_all = query.all()
    garden_care_tasks_all = (
        [new_data.to_dict() for new_data in garden_care_tasks_all]
        if garden_care_tasks_all
        else garden_care_tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_care_tasks_all": garden_care_tasks_all},
    }
    return res


async def get_garden_journal_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenJournalEntries)

    garden_journal_entries_all = query.all()
    garden_journal_entries_all = (
        [new_data.to_dict() for new_data in garden_journal_entries_all]
        if garden_journal_entries_all
        else garden_journal_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_journal_entries_all": garden_journal_entries_all},
    }
    return res


async def get_plant_library(
    request: Request,
    db: Session,
):

    query = db.query(models.PlantLibrary)

    plant_library_all = query.all()
    plant_library_all = (
        [new_data.to_dict() for new_data in plant_library_all]
        if plant_library_all
        else plant_library_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plant_library_all": plant_library_all},
    }
    return res


async def get_garden_nursery_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenNurseryItems)

    garden_nursery_items_all = query.all()
    garden_nursery_items_all = (
        [new_data.to_dict() for new_data in garden_nursery_items_all]
        if garden_nursery_items_all
        else garden_nursery_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_nursery_items_all": garden_nursery_items_all},
    }
    return res


async def get_garden_nursery_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenNurseryItems)
    query = query.filter(and_(models.GardenNurseryItems.id == id))

    garden_nursery_items_one = query.first()

    garden_nursery_items_one = (
        (
            garden_nursery_items_one.to_dict()
            if hasattr(garden_nursery_items_one, "to_dict")
            else vars(garden_nursery_items_one)
        )
        if garden_nursery_items_one
        else garden_nursery_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_nursery_items_one": garden_nursery_items_one},
    }
    return res


async def post_garden_nursery_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenNurseryItems,
):
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    quantity_needed: Union[int, float] = raw_data.quantity_needed
    is_purchased: Union[int, float] = raw_data.is_purchased
    custom_note: str = raw_data.custom_note

    record_to_be_added = {
        "plant_id": plant_id,
        "custom_note": custom_note,
        "is_purchased": is_purchased,
        "garden_space_id": garden_space_id,
        "quantity_needed": quantity_needed,
    }
    new_garden_nursery_items = models.GardenNurseryItems(**record_to_be_added)
    db.add(new_garden_nursery_items)
    db.commit()
    db.refresh(new_garden_nursery_items)
    garden_nursery_items_inserted_record = new_garden_nursery_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_nursery_items_inserted_record": garden_nursery_items_inserted_record
        },
    }
    return res


async def put_garden_nursery_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenNurseryItemsId,
):
    id: str = raw_data.id
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    quantity_needed: Union[int, float] = raw_data.quantity_needed
    is_purchased: Union[int, float] = raw_data.is_purchased
    custom_note: str = raw_data.custom_note

    query = db.query(models.GardenNurseryItems)
    query = query.filter(and_(models.GardenNurseryItems.id == id))
    garden_nursery_items_edited_record = query.first()

    if garden_nursery_items_edited_record:
        for key, value in {
            "id": id,
            "plant_id": plant_id,
            "custom_note": custom_note,
            "is_purchased": is_purchased,
            "garden_space_id": garden_space_id,
            "quantity_needed": quantity_needed,
        }.items():
            setattr(garden_nursery_items_edited_record, key, value)

        db.commit()

        db.refresh(garden_nursery_items_edited_record)

        garden_nursery_items_edited_record = (
            garden_nursery_items_edited_record.to_dict()
            if hasattr(garden_nursery_items_edited_record, "to_dict")
            else vars(garden_nursery_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_nursery_items_edited_record": garden_nursery_items_edited_record
        },
    }
    return res


async def get_garden_layout_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenLayoutItems)

    garden_layout_items_all = query.all()
    garden_layout_items_all = (
        [new_data.to_dict() for new_data in garden_layout_items_all]
        if garden_layout_items_all
        else garden_layout_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_layout_items_all": garden_layout_items_all},
    }
    return res


async def get_garden_spaces(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenSpaces)

    garden_spaces_all = query.all()
    garden_spaces_all = (
        [new_data.to_dict() for new_data in garden_spaces_all]
        if garden_spaces_all
        else garden_spaces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_spaces_all": garden_spaces_all},
    }
    return res


async def get_garden_plant_palettes(
    request: Request,
    db: Session,
):

    query = db.query(models.GardenPlantPalettes)

    garden_plant_palettes_all = query.all()
    garden_plant_palettes_all = (
        [new_data.to_dict() for new_data in garden_plant_palettes_all]
        if garden_plant_palettes_all
        else garden_plant_palettes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_plant_palettes_all": garden_plant_palettes_all},
    }
    return res


async def get_plant_library_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlantLibrary)
    query = query.filter(and_(models.PlantLibrary.id == id))

    plant_library_one = query.first()

    plant_library_one = (
        (
            plant_library_one.to_dict()
            if hasattr(plant_library_one, "to_dict")
            else vars(plant_library_one)
        )
        if plant_library_one
        else plant_library_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plant_library_one": plant_library_one},
    }
    return res


async def post_plant_library(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlantLibrary,
):
    common_name: str = raw_data.common_name
    botanical_name: str = raw_data.botanical_name
    bloom_months: str = raw_data.bloom_months
    height_range: str = raw_data.height_range
    color_family: str = raw_data.color_family
    sun_requirement: str = raw_data.sun_requirement
    water_needs: str = raw_data.water_needs
    maintenance_level: str = raw_data.maintenance_level
    mood_tags: str = raw_data.mood_tags
    illustration_url: str = raw_data.illustration_url
    care_notes: str = raw_data.care_notes
    is_annual: Union[int, float] = raw_data.is_annual

    record_to_be_added = {
        "is_annual": is_annual,
        "mood_tags": mood_tags,
        "care_notes": care_notes,
        "common_name": common_name,
        "water_needs": water_needs,
        "bloom_months": bloom_months,
        "color_family": color_family,
        "height_range": height_range,
        "botanical_name": botanical_name,
        "sun_requirement": sun_requirement,
        "illustration_url": illustration_url,
        "maintenance_level": maintenance_level,
    }
    new_plant_library = models.PlantLibrary(**record_to_be_added)
    db.add(new_plant_library)
    db.commit()
    db.refresh(new_plant_library)
    plant_library_inserted_record = new_plant_library.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plant_library_inserted_record": plant_library_inserted_record},
    }
    return res


async def put_plant_library_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlantLibraryId,
):
    id: str = raw_data.id
    common_name: str = raw_data.common_name
    botanical_name: str = raw_data.botanical_name
    bloom_months: str = raw_data.bloom_months
    height_range: str = raw_data.height_range
    color_family: str = raw_data.color_family
    sun_requirement: str = raw_data.sun_requirement
    water_needs: str = raw_data.water_needs
    maintenance_level: str = raw_data.maintenance_level
    mood_tags: str = raw_data.mood_tags
    illustration_url: str = raw_data.illustration_url
    care_notes: str = raw_data.care_notes
    is_annual: Union[int, float] = raw_data.is_annual

    query = db.query(models.PlantLibrary)
    query = query.filter(and_(models.PlantLibrary.id == id))
    plant_library_edited_record = query.first()

    if plant_library_edited_record:
        for key, value in {
            "id": id,
            "is_annual": is_annual,
            "mood_tags": mood_tags,
            "care_notes": care_notes,
            "common_name": common_name,
            "water_needs": water_needs,
            "bloom_months": bloom_months,
            "color_family": color_family,
            "height_range": height_range,
            "botanical_name": botanical_name,
            "sun_requirement": sun_requirement,
            "illustration_url": illustration_url,
            "maintenance_level": maintenance_level,
        }.items():
            setattr(plant_library_edited_record, key, value)

        db.commit()

        db.refresh(plant_library_edited_record)

        plant_library_edited_record = (
            plant_library_edited_record.to_dict()
            if hasattr(plant_library_edited_record, "to_dict")
            else vars(plant_library_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plant_library_edited_record": plant_library_edited_record},
    }
    return res


async def delete_plant_library_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlantLibrary)
    query = query.filter(and_(models.PlantLibrary.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        plant_library_deleted = record_to_delete.to_dict()
    else:
        plant_library_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"plant_library_deleted": plant_library_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """uOBhZS6bBEfNe-Ex_bsYE3DrZoUbV9gn-89mklhMsl4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_garden_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenJournalEntries)
    query = query.filter(and_(models.GardenJournalEntries.id == id))

    garden_journal_entries_one = query.first()

    garden_journal_entries_one = (
        (
            garden_journal_entries_one.to_dict()
            if hasattr(garden_journal_entries_one, "to_dict")
            else vars(garden_journal_entries_one)
        )
        if garden_journal_entries_one
        else garden_journal_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_journal_entries_one": garden_journal_entries_one},
    }
    return res


async def post_garden_journal_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenJournalEntries,
):
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    entry_type: str = raw_data.entry_type
    content: str = raw_data.content
    photo_url: str = raw_data.photo_url
    tagged_plant_ids: str = raw_data.tagged_plant_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "photo_url": photo_url,
        "entry_type": entry_type,
        "created_at_dt": created_at_dt,
        "garden_space_id": garden_space_id,
        "tagged_plant_ids": tagged_plant_ids,
    }
    new_garden_journal_entries = models.GardenJournalEntries(**record_to_be_added)
    db.add(new_garden_journal_entries)
    db.commit()
    db.refresh(new_garden_journal_entries)
    garden_journal_entries_inserted_record = new_garden_journal_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_journal_entries_inserted_record": garden_journal_entries_inserted_record
        },
    }
    return res


async def put_garden_journal_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenJournalEntriesId,
):
    id: str = raw_data.id
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    entry_type: str = raw_data.entry_type
    content: str = raw_data.content
    photo_url: str = raw_data.photo_url
    tagged_plant_ids: str = raw_data.tagged_plant_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GardenJournalEntries)
    query = query.filter(and_(models.GardenJournalEntries.id == id))
    garden_journal_entries_edited_record = query.first()

    if garden_journal_entries_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "photo_url": photo_url,
            "entry_type": entry_type,
            "created_at_dt": created_at_dt,
            "garden_space_id": garden_space_id,
            "tagged_plant_ids": tagged_plant_ids,
        }.items():
            setattr(garden_journal_entries_edited_record, key, value)

        db.commit()

        db.refresh(garden_journal_entries_edited_record)

        garden_journal_entries_edited_record = (
            garden_journal_entries_edited_record.to_dict()
            if hasattr(garden_journal_entries_edited_record, "to_dict")
            else vars(garden_journal_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_journal_entries_edited_record": garden_journal_entries_edited_record
        },
    }
    return res


async def delete_garden_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenJournalEntries)
    query = query.filter(and_(models.GardenJournalEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_journal_entries_deleted = record_to_delete.to_dict()
    else:
        garden_journal_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_journal_entries_deleted": garden_journal_entries_deleted},
    }
    return res


async def get_garden_care_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenCareTasks)
    query = query.filter(and_(models.GardenCareTasks.id == id))

    garden_care_tasks_one = query.first()

    garden_care_tasks_one = (
        (
            garden_care_tasks_one.to_dict()
            if hasattr(garden_care_tasks_one, "to_dict")
            else vars(garden_care_tasks_one)
        )
        if garden_care_tasks_one
        else garden_care_tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_care_tasks_one": garden_care_tasks_one},
    }
    return res


async def post_garden_care_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenCareTasks,
):
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    month: Union[int, float] = raw_data.month
    task_type: str = raw_data.task_type
    description: str = raw_data.description
    is_completed: Union[int, float] = raw_data.is_completed
    user_note: str = raw_data.user_note
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)

    record_to_be_added = {
        "month": month,
        "plant_id": plant_id,
        "task_type": task_type,
        "user_note": user_note,
        "description": description,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "garden_space_id": garden_space_id,
    }
    new_garden_care_tasks = models.GardenCareTasks(**record_to_be_added)
    db.add(new_garden_care_tasks)
    db.commit()
    db.refresh(new_garden_care_tasks)
    garden_care_tasks_inserted_record = new_garden_care_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_care_tasks_inserted_record": garden_care_tasks_inserted_record
        },
    }
    return res


async def put_garden_care_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenCareTasksId,
):
    id: str = raw_data.id
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    month: Union[int, float] = raw_data.month
    task_type: str = raw_data.task_type
    description: str = raw_data.description
    is_completed: Union[int, float] = raw_data.is_completed
    user_note: str = raw_data.user_note
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)

    query = db.query(models.GardenCareTasks)
    query = query.filter(and_(models.GardenCareTasks.id == id))
    garden_care_tasks_edited_record = query.first()

    if garden_care_tasks_edited_record:
        for key, value in {
            "id": id,
            "month": month,
            "plant_id": plant_id,
            "task_type": task_type,
            "user_note": user_note,
            "description": description,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "garden_space_id": garden_space_id,
        }.items():
            setattr(garden_care_tasks_edited_record, key, value)

        db.commit()

        db.refresh(garden_care_tasks_edited_record)

        garden_care_tasks_edited_record = (
            garden_care_tasks_edited_record.to_dict()
            if hasattr(garden_care_tasks_edited_record, "to_dict")
            else vars(garden_care_tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_care_tasks_edited_record": garden_care_tasks_edited_record},
    }
    return res


async def delete_garden_care_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenCareTasks)
    query = query.filter(and_(models.GardenCareTasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_care_tasks_deleted = record_to_delete.to_dict()
    else:
        garden_care_tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_care_tasks_deleted": garden_care_tasks_deleted},
    }
    return res


async def get_garden_plant_palettes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenPlantPalettes)
    query = query.filter(and_(models.GardenPlantPalettes.id == id))

    garden_plant_palettes_one = query.first()

    garden_plant_palettes_one = (
        (
            garden_plant_palettes_one.to_dict()
            if hasattr(garden_plant_palettes_one, "to_dict")
            else vars(garden_plant_palettes_one)
        )
        if garden_plant_palettes_one
        else garden_plant_palettes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_plant_palettes_one": garden_plant_palettes_one},
    }
    return res


async def post_garden_plant_palettes(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenPlantPalettes,
):
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    quantity: Union[int, float] = raw_data.quantity
    notes: str = raw_data.notes
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "notes": notes,
        "plant_id": plant_id,
        "quantity": quantity,
        "added_at_dt": added_at_dt,
        "garden_space_id": garden_space_id,
    }
    new_garden_plant_palettes = models.GardenPlantPalettes(**record_to_be_added)
    db.add(new_garden_plant_palettes)
    db.commit()
    db.refresh(new_garden_plant_palettes)
    garden_plant_palettes_inserted_record = new_garden_plant_palettes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_plant_palettes_inserted_record": garden_plant_palettes_inserted_record
        },
    }
    return res


async def put_garden_plant_palettes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenPlantPalettesId,
):
    id: str = raw_data.id
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_id: Union[int, float] = raw_data.plant_id
    quantity: Union[int, float] = raw_data.quantity
    notes: str = raw_data.notes
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.GardenPlantPalettes)
    query = query.filter(and_(models.GardenPlantPalettes.id == id))
    garden_plant_palettes_edited_record = query.first()

    if garden_plant_palettes_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "plant_id": plant_id,
            "quantity": quantity,
            "added_at_dt": added_at_dt,
            "garden_space_id": garden_space_id,
        }.items():
            setattr(garden_plant_palettes_edited_record, key, value)

        db.commit()

        db.refresh(garden_plant_palettes_edited_record)

        garden_plant_palettes_edited_record = (
            garden_plant_palettes_edited_record.to_dict()
            if hasattr(garden_plant_palettes_edited_record, "to_dict")
            else vars(garden_plant_palettes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_plant_palettes_edited_record": garden_plant_palettes_edited_record
        },
    }
    return res


async def delete_garden_plant_palettes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenPlantPalettes)
    query = query.filter(and_(models.GardenPlantPalettes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_plant_palettes_deleted = record_to_delete.to_dict()
    else:
        garden_plant_palettes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_plant_palettes_deleted": garden_plant_palettes_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """uOBhZS6bBEfNe-Ex_bsYE3DrZoUbV9gn-89mklhMsl4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_garden_layout_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenLayoutItems)
    query = query.filter(and_(models.GardenLayoutItems.id == id))

    garden_layout_items_one = query.first()

    garden_layout_items_one = (
        (
            garden_layout_items_one.to_dict()
            if hasattr(garden_layout_items_one, "to_dict")
            else vars(garden_layout_items_one)
        )
        if garden_layout_items_one
        else garden_layout_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_layout_items_one": garden_layout_items_one},
    }
    return res


async def post_garden_layout_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenLayoutItems,
):
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_palette_id: Union[int, float] = raw_data.plant_palette_id
    x_position: Union[int, float] = raw_data.x_position
    y_position: Union[int, float] = raw_data.y_position
    placed_at_dt: str = convert_to_datetime(raw_data.placed_at_dt)

    record_to_be_added = {
        "x_position": x_position,
        "y_position": y_position,
        "placed_at_dt": placed_at_dt,
        "garden_space_id": garden_space_id,
        "plant_palette_id": plant_palette_id,
    }
    new_garden_layout_items = models.GardenLayoutItems(**record_to_be_added)
    db.add(new_garden_layout_items)
    db.commit()
    db.refresh(new_garden_layout_items)
    garden_layout_items_inserted_record = new_garden_layout_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_layout_items_inserted_record": garden_layout_items_inserted_record
        },
    }
    return res


async def put_garden_layout_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenLayoutItemsId,
):
    id: str = raw_data.id
    garden_space_id: Union[int, float] = raw_data.garden_space_id
    plant_palette_id: Union[int, float] = raw_data.plant_palette_id
    x_position: Union[int, float] = raw_data.x_position
    y_position: Union[int, float] = raw_data.y_position
    placed_at_dt: str = convert_to_datetime(raw_data.placed_at_dt)

    query = db.query(models.GardenLayoutItems)
    query = query.filter(and_(models.GardenLayoutItems.id == id))
    garden_layout_items_edited_record = query.first()

    if garden_layout_items_edited_record:
        for key, value in {
            "id": id,
            "x_position": x_position,
            "y_position": y_position,
            "placed_at_dt": placed_at_dt,
            "garden_space_id": garden_space_id,
            "plant_palette_id": plant_palette_id,
        }.items():
            setattr(garden_layout_items_edited_record, key, value)

        db.commit()

        db.refresh(garden_layout_items_edited_record)

        garden_layout_items_edited_record = (
            garden_layout_items_edited_record.to_dict()
            if hasattr(garden_layout_items_edited_record, "to_dict")
            else vars(garden_layout_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garden_layout_items_edited_record": garden_layout_items_edited_record
        },
    }
    return res


async def delete_garden_layout_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenLayoutItems)
    query = query.filter(and_(models.GardenLayoutItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_layout_items_deleted = record_to_delete.to_dict()
    else:
        garden_layout_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_layout_items_deleted": garden_layout_items_deleted},
    }
    return res


async def get_garden_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenSpaces)
    query = query.filter(and_(models.GardenSpaces.id == id))

    garden_spaces_one = query.first()

    garden_spaces_one = (
        (
            garden_spaces_one.to_dict()
            if hasattr(garden_spaces_one, "to_dict")
            else vars(garden_spaces_one)
        )
        if garden_spaces_one
        else garden_spaces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_spaces_one": garden_spaces_one},
    }
    return res


async def post_garden_spaces(
    request: Request,
    db: Session,
    raw_data: schemas.PostGardenSpaces,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    zone: str = raw_data.zone
    sun_level: str = raw_data.sun_level
    soil_type: str = raw_data.soil_type
    dimensions: str = raw_data.dimensions
    maintenance_level: str = raw_data.maintenance_level
    mood: str = raw_data.mood
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "mood": mood,
        "name": name,
        "zone": zone,
        "user_id": user_id,
        "soil_type": soil_type,
        "sun_level": sun_level,
        "dimensions": dimensions,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "maintenance_level": maintenance_level,
    }
    new_garden_spaces = models.GardenSpaces(**record_to_be_added)
    db.add(new_garden_spaces)
    db.commit()
    db.refresh(new_garden_spaces)
    garden_spaces_inserted_record = new_garden_spaces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_spaces_inserted_record": garden_spaces_inserted_record},
    }
    return res


async def put_garden_spaces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGardenSpacesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    zone: str = raw_data.zone
    sun_level: str = raw_data.sun_level
    soil_type: str = raw_data.soil_type
    dimensions: str = raw_data.dimensions
    maintenance_level: str = raw_data.maintenance_level
    mood: str = raw_data.mood
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GardenSpaces)
    query = query.filter(and_(models.GardenSpaces.id == id))
    garden_spaces_edited_record = query.first()

    if garden_spaces_edited_record:
        for key, value in {
            "id": id,
            "mood": mood,
            "name": name,
            "zone": zone,
            "user_id": user_id,
            "soil_type": soil_type,
            "sun_level": sun_level,
            "dimensions": dimensions,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "maintenance_level": maintenance_level,
        }.items():
            setattr(garden_spaces_edited_record, key, value)

        db.commit()

        db.refresh(garden_spaces_edited_record)

        garden_spaces_edited_record = (
            garden_spaces_edited_record.to_dict()
            if hasattr(garden_spaces_edited_record, "to_dict")
            else vars(garden_spaces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_spaces_edited_record": garden_spaces_edited_record},
    }
    return res


async def delete_garden_spaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenSpaces)
    query = query.filter(and_(models.GardenSpaces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_spaces_deleted = record_to_delete.to_dict()
    else:
        garden_spaces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_spaces_deleted": garden_spaces_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ1eGF5dXNoc290aUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI4YjU3N2U5ODk3MDM0NTJhYTU3NTY4OTM5MGI1MDA1ZSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjMyMjk1NSwgImV4cGlyeV90aW1lIjogMTc4MjMyMjk1NX22GdH_oIDADxZdw8cxL5wqj90aZGLMTEVUryTYfBUrmEgKd_oD49D2A0yMi2-rU2OsOO5vBGVaxbjFUosVO0YF",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_7a24596813104ab4881eb7df69c3d6cd",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_garden_nursery_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GardenNurseryItems)
    query = query.filter(and_(models.GardenNurseryItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garden_nursery_items_deleted = record_to_delete.to_dict()
    else:
        garden_nursery_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garden_nursery_items_deleted": garden_nursery_items_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
