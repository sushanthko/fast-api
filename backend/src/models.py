from enum import StrEnum
from typing import Optional

from sqlmodel import SQLModel, Field, Relationship


class InputBase(SQLModel):
    file: str
    identifier: str
    description: str | None = None
    meta: str | None = None

    dataset_id: Optional[int] = Field(default=None, foreign_key='dataset.id')


class Input(InputBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    dataset: Optional['Dataset'] = Relationship(back_populates='inputs')


class InputRead(InputBase):
    id: int


class InputCreate(InputBase):
    dataset_id: int | None = None


class InputUpdate(SQLModel):
    file: str | None = None
    identifier: str | None = None
    description: str | None = None
    meta: str | None = None
    dataset_id: int | None = None


class DatasetBase(SQLModel):
    directory: str
    description: str | None = None


class Dataset(DatasetBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    inputs: list[Input] = Relationship(back_populates='dataset', sa_relationship_kwargs=dict(cascade='all, delete'))


class DatasetRead(DatasetBase):
    id: int


class DatasetCreate(DatasetBase):
    inputs: list[InputCreate]


class DatasetUpdate(SQLModel):
    directory: str | None = None
    description: str | None = None


class Status(StrEnum):
    PROCESSING = 'Processing'
    TO_LABEL = 'To label'
    LABELLED = 'Labelled'
    PROCESSED = 'Processing completed'


class Source(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    path: str
    file: str
    url: str
    title: str


class Layer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source: Optional[Source] = Relationship(sa_relationship_kwargs=dict(cascade='all, delete'))
    label: str
    area: float
    pixels: int
    identifier: str

    resource_id: Optional[int] = Field(default=None, foreign_key='resource.id')
    resource: Optional['Resource'] = Relationship(back_populates='layers')

    layer_source_id: Optional[int] = Field(default=None, foreign_key='source.id')


class Resource(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    original: Optional[Source] = Relationship(
        sa_relationship_kwargs=dict(foreign_keys='[Resource.original_source_id]', cascade='all, delete'))
    output: Optional[Source] = Relationship(
        sa_relationship_kwargs=dict(foreign_keys='[Resource.output_source_id]', cascade='all, delete'))

    layers: list[Layer] = Relationship(back_populates='resource', sa_relationship_kwargs=dict(cascade='all, delete'))

    original_source_id: Optional[int] = Field(default=None, foreign_key='source.id')
    output_source_id: Optional[int] = Field(default=None, foreign_key='source.id')

    result_id: Optional[int] = Field(default=None, foreign_key='result.id')
    result: Optional['Result'] = Relationship(back_populates='resources')


class Result(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    status: Status
    directory: str

    resources: list[Resource] = Relationship(back_populates='result',
                                             sa_relationship_kwargs=dict(cascade='all, delete'))


class Label(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    type: str
    value: str
    directory: str


class LayerUpdate(SQLModel):
    id: int
    label: str
    source: Source


class Data(SQLModel):
    layers: list[LayerUpdate]
