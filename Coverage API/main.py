from typing import Dict, List

from fastapi import FastAPI
from pydantic import BaseModel

import coverage as cov


class Item(BaseModel):
    latitude: float
    longitude: float


class CoordsJsonModel(BaseModel):
    coords: Dict[str, Item]
    tech: List[str]

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "coords": {
                        "item1": {
                            "latitude": 4.62683,
                            "longitude": -74.1378
                        },
                        "item2": {
                            "latitude": 6.2443,
                            "longitude": -75.5735
                        }
                    },
                      "tech": ["NR", "UNIRED", "LTE", "UMTS"]
                }
            ]
        }


app = FastAPI()


@app.post("/coords")
async def get_coverage(json_data: CoordsJsonModel):
    result = {"message": "Received JSON"}
    coords_dict = json_data.model_dump()
    result["json_data"] = cov.process_coordinates(coords_dict)
    return result
