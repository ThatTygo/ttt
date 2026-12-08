"""Ereleden: iedereen die is ingelogd kan ze zien, admins beheren ze."""

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from .. import schemas
from ..auth import current_user, require_role
from ..db import get_db
from ..models import HonoraryMember, now
from .profiles import read_photo

router = APIRouter(prefix="/api/ereleden", tags=["ereleden"], dependencies=[Depends(current_user)])
admin_only = [Depends(require_role("admin"))]


def _get(db: DbSession, member_id: int) -> HonoraryMember:
    member = db.get(HonoraryMember, member_id)
    if member is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Erelid niet gevonden.")
    return member


@router.get("", response_model=list[schemas.HonoraryMemberOut])
def list_honorary(db: DbSession = Depends(get_db)):
    # Langst benoemd bovenaan; zonder datum onderaan.
    query = select(HonoraryMember).order_by(HonoraryMember.appointed_on.asc().nulls_last(), HonoraryMember.name)
    return db.scalars(query).all()


@router.post("", response_model=schemas.HonoraryMemberOut, status_code=status.HTTP_201_CREATED, dependencies=admin_only)
def create_honorary(data: schemas.HonoraryMemberIn, db: DbSession = Depends(get_db)):
    member = HonoraryMember(**data.model_dump())
    db.add(member)
    db.commit()
    return member


@router.put("/{member_id}", response_model=schemas.HonoraryMemberOut, dependencies=admin_only)
def update_honorary(member_id: int, data: schemas.HonoraryMemberIn, db: DbSession = Depends(get_db)):
    member = _get(db, member_id)
    for key, value in data.model_dump().items():
        setattr(member, key, value)
    db.commit()
    return member


@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=admin_only)
def delete_honorary(member_id: int, db: DbSession = Depends(get_db)):
    db.delete(_get(db, member_id))
    db.commit()


@router.get("/{member_id}/foto", include_in_schema=False)
def get_photo(member_id: int, db: DbSession = Depends(get_db)):
    member = _get(db, member_id)
    if member.photo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Geen foto.")
    return Response(member.photo, media_type="image/webp",
                    headers={"Cache-Control": "private, max-age=31536000, immutable"})


@router.put("/{member_id}/foto", response_model=schemas.HonoraryMemberOut, dependencies=admin_only)
async def upload_photo(member_id: int, request: Request, db: DbSession = Depends(get_db)):
    member = _get(db, member_id)
    member.photo = await read_photo(request)
    member.photo_updated_at = now()
    db.commit()
    return member


@router.delete("/{member_id}/foto", response_model=schemas.HonoraryMemberOut, dependencies=admin_only)
def delete_photo(member_id: int, db: DbSession = Depends(get_db)):
    member = _get(db, member_id)
    member.photo = None
    member.photo_updated_at = None
    db.commit()
    return member
