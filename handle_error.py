from fastapi import HTTPException, status

def get_object_from_db_or_404(db, 
                              model,
                              object_id):

    object_from_db = db.get(model, object_id)
    if object_from_db is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Object doesn't exist"
        )
    return object_from_db

def raise_http_exception_401():
    raise HTTPException(
        status_code=401,
        detail="Unauthorized"
    )

def raise_not_found_error_404():
    raise HTTPException(
        status_code=404,
        detail="Not Found"
    )


