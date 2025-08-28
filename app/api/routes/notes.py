from fastapi import APIRouter, Depends, HTTPException, status

from app.application.services.note_service import NoteService
from app.application.dtos.note_dtos import (
    NoteCreateRequest,
    NoteUpdateRequest,
    NoteResponse,
    NoteListResponse
)
from app.api.dependencies.dependencies import get_note_service, get_current_user_id
from app.domain.exceptions.exceptions import (
    NoteNotFoundException,
    UnauthorizedAccessException
)

router = APIRouter()


@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    request: NoteCreateRequest,
    user_id: int = Depends(get_current_user_id),
    note_service: NoteService = Depends(get_note_service)
):
    try:
        return await note_service.create_note(request, user_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/", response_model=NoteListResponse)
async def get_user_notes(
    user_id: int = Depends(get_current_user_id),
    note_service: NoteService = Depends(get_note_service)
):
    try:
        return await note_service.get_user_notes(user_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: int,
    user_id: int = Depends(get_current_user_id),
    note_service: NoteService = Depends(get_note_service)
):
    try:
        return await note_service.get_note(note_id, user_id)
    except NoteNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except UnauthorizedAccessException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int,
    request: NoteUpdateRequest,
    user_id: int = Depends(get_current_user_id),
    note_service: NoteService = Depends(get_note_service)
):
    try:
        return await note_service.update_note(note_id, request, user_id)
    except NoteNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except UnauthorizedAccessException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    user_id: int = Depends(get_current_user_id),
    note_service: NoteService = Depends(get_note_service)
):
    try:
        result = await note_service.delete_note(note_id, user_id)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Note with id {note_id} not found"
            )
    except NoteNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except UnauthorizedAccessException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )