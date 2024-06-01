import logging
from contextlib import asynccontextmanager
from http import HTTPStatus
from typing import Annotated, Type

from fastapi import FastAPI, HTTPException, Path, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse, Response, RedirectResponse, FileResponse
from starlette.staticfiles import StaticFiles

from .constants import ASSETS_DIR, OUTPUT_DIR
from .dbutils import create_db_and_tables
from .ipconstants import MAX_COLORS
from .models import Data, Status, InputBase, DatasetBase
from .service import segment_images, load_results, result_directories, list_labels, label_layers, \
    process_results, get_images, save_image_data, populate_database, check_process_status, clear_database, \
    asset_directories, save_labels, list_input_files, save_input_data, get_input_data
from .utils import create_dir, setup_logger, delete_directory, build_path_string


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

    clear_database(sample_dir)


app = FastAPI(lifespan=lifespan, redoc_url='/redoc')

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


# @app.get('/', summary='Redirects to docs')
# async def home():
#     return RedirectResponse('docs')


@app.get('/segment/{img_dir}', summary='Segment images in the provided directory', tags=['Administrator'])
async def segment(img_dir: ValidPathStringType, bg_tasks: BackgroundTasks, max_colors: int | None = MAX_COLORS):
    process_status = check_process_status(img_dir)

    if process_status is None or process_status != Status.PROCESSING:
        bg_tasks.add_task(segment_images, img_dir, max_colors)

        return Response(f"Image segmentation has been initiated for [{img_dir}] directory")
    else:
        return Response(f"Image segmentation is in progress for [{img_dir}] directory")


@app.get('/status/{img_dir}', summary='Get segmentation status for the provided directory', tags=['Administrator'])
async def status(img_dir: ValidPathStringType):
    return check_process_status(img_dir)


@app.get('/results/{directory}', summary='Get segmentation result for the provided directory', tags=['User'])
async def results(directory: ValidPathStringType, image: str | None = None, mode: str | None = None):
    try:
        return JSONResponse(load_results(directory, image, mode))
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


# @app.post('/data', tags=['Administrator'])
# async def data(image_data: DatasetBase):
#     try:
#         save_image_data(image_data)
#     except Exception as e:
#         raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))
#
#     directory = image_data.directory
#
#     return Response(f"Metadata saved for [{directory if directory is not None else 'root'}] directory")


@app.post('/data/{asset_dir}', summary='Update data for images in the provided directory', tags=['Administrator'])
async def asset_data(asset_dir: ValidPathStringType, input_data: InputBase):
    try:
        save_input_data(asset_dir, input_data)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))

    return Response(f"Metadata saved for [{input_data.file}]")


@app.get('/data/{asset_dir}', summary='Get data for the provided image file and directory', tags=['Administrator'])
async def asset(asset_dir: ValidPathStringType, file: RequiredQueryStringType):
    try:
        return get_input_data(asset_dir, file)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.get('/directories', summary='Get a list of existing result directories', tags=['User'])
async def directories():
    return result_directories()


@app.get('/admin/directories', summary='Get a list of all asset directories', tags=['Administrator'])
async def admin_directories():
    return asset_directories()


@app.get('/admin/files/{img_dir}', summary='Get a list of image files in the provided directory',
         tags=['Administrator'])
async def admin_inputs(img_dir: ValidPathStringType):
    return list_input_files(img_dir)


@app.get('/labels/{img_dir}', summary='Get a list of labels for the provided directory',
         tags=['Administrator', 'User'])
async def labels(img_dir: ValidPathStringType):
    return list_labels(img_dir)


@app.post('/labels/{img_dir}', summary='Update labels for the provided directory', tags=['Administrator'])
async def admin_labels(img_dir: str, label_list: list[str]):
    try:
        save_labels(img_dir, label_list)

        return Response(f"Labels created for [{img_dir}] directory")
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.post('/process/{img_dir}', summary='Update image layer labels for the provided directory', tags=['User'])
async def layer_labels(img_dir: str, layer_data: Data):
    try:
        return JSONResponse(label_layers(img_dir, layer_data))
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.get('/process/{img_dir}', summary='Process image layer labels for the provided directory', tags=['User'])
async def process(img_dir: ValidPathStringType):
    try:
        return JSONResponse(process_results(img_dir))
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@app.get('/images/{img_dir}', summary='Get layer image for the provided directory and parameters', tags=['Client'])
async def images(img_dir: ValidPathStringType, layer: RequiredQueryStringType, identifier: RequiredQueryStringType):
    try:
        image_path = get_images(img_dir, layer, identifier)

        if image_path is None:
            return Response('No image found', status_code=HTTPStatus.BAD_REQUEST)

        return FileResponse(image_path, media_type='image/png')
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))
