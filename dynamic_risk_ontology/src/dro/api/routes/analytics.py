from fastapi import APIRouter, HTTPException
from ontology.connector import get_neo4j_connector

router = APIRouter()


@router.get("/entity/{entity_id}/inferred_risks")
def entity_inferred_risks(entity_id: str):
    conn = get_neo4j_connector()
    data = conn.get_entity_with_risks(entity_id=entity_id)
    if not data:
        raise HTTPException(status_code=404, detail="entity not found or not approved")
    return data
