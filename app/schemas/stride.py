from enum import Enum
from typing import List, Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict

class Category(str, Enum):
    Spoofing = "Spoofing"
    Tampering = "Tampering"
    Repudiation = "Repudiation"
    InformationDisclosure = "Information Disclosure"
    DenialOfService = "Denial of Service"
    ElevationOfPrivilege = "Elevation of Privilege"

class TargetType(str, Enum):
    element = "element"
    flow = "flow"

class Severity(str, Enum):
    Low = "Low"
    Medium = "Medium"
    High = "High"

class Element(BaseModel):
    name: str = Field(..., min_length=1)
    type: Literal["component", "datastore", "actor", "boundary"]

class DataFlow(BaseModel):
    from_: str = Field(..., alias="from")
    to: str
    data: str

class Threat(BaseModel):
    category: Category
    target_type: TargetType
    target_name: str
    description: str = Field(..., min_length=3)
    severity: Severity
    mitigations: List[str] = Field(default_factory=list)

    @field_validator("mitigations", mode="before")
    @classmethod
    def ensure_list(cls, v):
        if v is None:
            return []
        return v

class StrideReport(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    diagram_summary: str
    assumptions: List[str] = Field(default_factory=list)
    elements: List[Element] = Field(default_factory=list)
    data_flows: List[DataFlow] = Field(default_factory=list, alias="data_flows")
    threats: List[Threat] = Field(default_factory=list)
