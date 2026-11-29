from pydantic import BaseModel


class DataSourceInfo(BaseModel):
    name: str
    description: str
    publisher: str
    catalog_id: str
    endpoint_url: str
    update_cadence: str
    is_real_time: bool = False
    disclaimer: str
