import logging
from contextlib import asynccontextmanager
from http import HTTPStatus
from typing import Annotated, Type

from fastapi import FastAPI, HTTPException, Path, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse, Response, RedirectResponse, FileResponse
from starlette.staticfiles import StaticFiles

from src.constants import ASSETS_DIR, OUTPUT_DIR, SQLITE_FILE
from src.dbutils import create_db_and_tables
from src.ipconstants import MAX_COLORS
from src.models import DatasetCreate, Data, Status
from src.service import segment_images, load_results, result_directories, list_labels, label_layers, \
    process_results, get_images, save_image_data, populate_database, check_process_status
from src.utils import create_dir, setup_logger, delete_file, delete_directory, build_path_string


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_db_and_tables()

    populate_database()

    sample_dir = 'sample'
    segment_images(sample_dir, MAX_COLORS)

    yield

    sample_output_dir = build_path_string(OUTPUT_DIR, sample_dir)

    logger.info(f"Deleting output directory [{sample_output_dir}]")

    delete_directory(sample_output_dir)

    logger.info(f"Deleting [{SQLITE_FILE}]")

    delete_file(SQLITE_FILE)


app = FastAPI(lifespan=lifespan)

logger = setup_logger(logging.getLogger(__name__))

logger.info('API is starting up')

create_dir(OUTPUT_DIR)

app.mount('/assets', StaticFiles(directory=ASSETS_DIR), name='assets')
app.mount('/output', StaticFiles(directory=OUTPUT_DIR), name='output')

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

ValidPathStringType: Type[str] = Annotated[
    str,
    Path(
        description='String, must not contain whitespaces or characters outside [a-zA-Z0-9\_\-].',
        json_schema_extra={'example': 'Fall2023_strong-demand'},
        pattern=r'^\S*$'
    )
]

RequiredQueryStringType: Type[str] = Annotated[str, Query()]


@app.get('/', summary='Redirects to docs')
async def home():
    return RedirectResponse('docs')


@app.get('/segment/{img_dir}')
async def segment(img_dir: ValidPathStringType, bg_tasks: BackgroundTasks, max_colors: int | None = MAX_COLORS):
    status = check_process_status(img_dir)

    if status is None or status != Status.PROCESSING:
        bg_tasks.add_task(segment_images, img_dir, max_colors)

        return Response(f"Image segmentation has been initiated for [{img_dir}] directory")
    else:
        return Response(f"Image segmentation is in progress for [{img_dir}] directory")


@app.get('/results/{directory}')
async def results(directory: ValidPathStringType, image: str | None = None):
    try:
        return JSONResponse(load_results(directory, image))
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.post('/data')
async def data(image_data: DatasetCreate):
    try:
        save_image_data(image_data)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))

    directory = image_data.directory

    return Response(f"Metadata saved for [{directory if directory is not None else 'root'}] directory")


@app.get('/directories')
async def directories():
    return result_directories()


@app.get('/labels/{img_dir}')
async def labels(img_dir: ValidPathStringType):
    return list_labels(img_dir)


@app.post('/labels/{img_dir}')
async def labels(img_dir: str, layer_data: Data):
    try:
        label_layers(img_dir, layer_data)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.get('/process/{img_dir}')
async def process(img_dir: ValidPathStringType):
    try:
        process_results(img_dir)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.get('/images/{img_dir}')
async def images(img_dir: ValidPathStringType, layer: RequiredQueryStringType, identifier: RequiredQueryStringType):
    try:
        image_path = get_images(img_dir, layer, identifier)

        if image_path is None:
            return Response('No image found', status_code=HTTPStatus.BAD_REQUEST)

        return FileResponse(image_path, media_type='image/png')
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))
