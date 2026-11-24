from fastapi import HTTPException

def get_object_from_db_or_404(db, 
                              model,
                              object_id):

    object_from_db = db.get(model, object_id)
    if object_from_db is None:
        raise HTTPException(
            status_code = 404,
            detail="Object doesn't exist"
        )
    return object_from_db
