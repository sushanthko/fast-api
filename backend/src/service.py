import logging

import cv2
import numpy as np
from sqlalchemy.exc import NoResultFound
from sqlmodel import Session, select, desc

from .constants import ASSETS_DIR, OUTPUT_DIR
from .dbutils import engine
from .iputils import select_optimal_k, perform_kmeans, generate_segmented_image, generate_layer, compute_pixel_area
from .models import Layer, Status, Result, Resource, Input, Dataset, Label, Data, InputBase, DatasetBase
from .utils import cleanstr, build_path_string, get_file_name, build_new_file_path, setup_logger, is_valid_input_file, \
    build_source, get_current_milliseconds_string, list_files_in_dir, list_inner_directories

logger = setup_logger(logging.getLogger(__name__))


def get_directory_result(directory, session) -> Result | None:
    try:
        return session.exec(select(Result).where(Result.directory == directory)).one()
    except NoResultFound:
        return None


def check_process_status(img_dir) -> Status | None:
    with Session(engine) as session:
        db_result = get_directory_result(img_dir, session)

    return None if db_result is None else db_result.status


def segment_images(img_dir, max_colors):
    with Session(engine) as session:
        processing_status = Status.PROCESSING

        db_result = get_directory_result(img_dir, session)

        if db_result is not None:
            session.delete(db_result)

        session.add(Result(status=processing_status, directory=img_dir))

        session.commit()

    try:
        segment_result = segment_internal(img_dir, max_colors)

        resources = segment_result['resources']

        max_layers = segment_result['max_layers']

        to_label_status = Status.TO_LABEL

        with Session(engine) as session:
            db_result = get_directory_result(img_dir, session)

            if db_result is None:
                session.add(Result(resources=resources, status=to_label_status, directory=img_dir))
            else:
                db_result.status = to_label_status
                db_result.resources = resources

                session.add(db_result)

            session.commit()

        labels = session.exec(select(Label).where(Label.directory == img_dir)).all()

        if len(labels) == 0:
            generate_generic_labels(img_dir, max_layers)
    except Exception as e:
        logger.exception(f"Error when segmenting images in [{img_dir}] directory", exc_info=e)

        with Session(engine) as session:
            db_result = get_directory_result(img_dir, session)

            if db_result is not None:
                session.delete(db_result)
                session.commit()


def load_results(directory, image_id, mode) -> object:
    if image_id is None:
        with Session(engine) as session:
            result = session.query(Result).where(Result.directory == directory).one()

            if mode is not None and mode == 'full':
                return [dict(original=dict(resource.original), output=dict(resource.output),
                             layers=[dict(data=dict(layer), source=dict(layer.source)) for layer in resource.layers])
                        for resource in result.resources]

            images = [dict(source=dict(resource.original), labelled=is_labelled(resource)) for resource in
                      result.resources]

        return dict(status=result.status.value, images=images)

    with Session(engine) as session:
        resource = session.query(Resource).where(Resource.original_source_id == image_id).one()

        original = dict(resource.original)
        output = dict(resource.output)
        layers = [dict(source=dict(layer.source), label=layer.label, id=layer.id) for layer in resource.layers]

    return dict(original=original, output=output, layers=layers)


def save_image_data(image_data: DatasetBase) -> None:
    logger.info(f"Saving image data: [{image_data}]")

    with Session(engine) as session:
        session.add(Dataset.model_validate(image_data))
        session.commit()


def save_input_data(asset_dir: str, input_data: InputBase) -> None:
    logger.info(f"Saving input data: [{input_data}]")

    with Session(engine) as session:
        dataset = session.exec(select(Dataset).where(Dataset.directory == asset_dir)).first()

        if dataset is None:
            dataset = Dataset(directory=asset_dir)

            dataset.inputs.append(Input.model_validate(input_data))

            session.add(dataset)
            session.commit()

            return

        db_input = session.exec(
            select(Input).where(Input.dataset_id == dataset.id, Input.file == input_data.file)).first()

        if db_input is None:
            dataset.inputs.append(Input.model_validate(input_data))

            session.add(dataset)
            session.commit()
        else:
            db_input.identifier = input_data.identifier
            db_input.description = input_data.description
            db_input.meta = input_data.meta

            session.add(db_input)
            session.commit()


def get_input_data(asset_dir: str, file: str) -> InputBase | None:
    with Session(engine) as session:
        db_input = session.exec(
            select(Input).join(Dataset).where(Dataset.directory == asset_dir, Input.file == file)).first()

    if db_input is None:
        return None

    return InputBase.model_validate(db_input)


def asset_directories():
    return list_inner_directories(ASSETS_DIR)


def list_input_files(directory: str) -> list[str]:
    files_dir = build_path_string(ASSETS_DIR, directory)

    return [f for f in list_files_in_dir(files_dir) if is_valid_input_file(build_path_string(files_dir, f))]


def result_directories():
    with Session(engine) as session:
        return session.exec(select(Result.directory)).all()


def list_labels(img_dir):
    with Session(engine) as session:
        results = session.exec(select(Label).where(Label.directory == img_dir).order_by(Label.id)).all()

    return results


def label_layers(img_dir: str, layer_data: Data) -> object:
    with Session(engine) as session:
        for layer in layer_data.layers:
            label = layer.label

            db_layer = session.get(Layer, layer.id)
            db_layer.label = label

            db_source = db_layer.source
            db_source.title = label

            session.add(db_layer)

        db_result = get_directory_result(img_dir, session)

        return dict(status=check_status_and_update(db_result, session))


def process_results(directory) -> object:
    with Session(engine) as session:
        db_result = get_directory_result(directory, session)

        return dict(status=update_status(db_result, Status.PROCESSED, session))


def check_status_and_update(db_result, session) -> Status:
    status = None

    for resource in db_result.resources:
        if not is_labelled(resource):
            status = Status.TO_LABEL
            break

        if status is not None:
            break

    if status is None:
        status = Status.LABELLED

    return update_status(db_result, status, session)


def is_labelled(resource: Resource) -> bool:
    for layer in resource.layers:
        if layer.label == '':
            return False

    return True


def update_status(db_result, status, session) -> Status:
    if db_result.status == status:
        return status
    else:
        db_result.status = status

        session.add(db_result)
        session.commit()

    return status


def populate_database():
    logger.info('Populating database with sample data')

    input_central = Input(file='central.jpg', description='', identifier='id-1', meta='')
    input_upper = Input(file='upper.jpg', description='', identifier='id-2', meta='')

    image_data = Dataset(directory='sample', description='', inputs=[input_central, input_upper])

    save_image_data(image_data)

    create_labels('sample', ['base', 'oxide', 'surface'])


def clear_database(directory: str) -> None:
    logger.info(f"Clearing [{directory}] data from the database")

    with Session(engine) as session:
        db_result = session.exec(select(Result).where(Result.directory == directory)).one()

        session.delete(db_result)

        db_dataset = session.exec(select(Dataset).where(Dataset.directory == directory)).one()

        session.delete(db_dataset)

        db_labels = session.exec(select(Label).where(Label.directory == directory)).all()

        for label in db_labels:
            session.delete(label)

        session.commit()


def get_images(img_dir: str, layer: str, identifier: str) -> str | None:
    with Session(engine) as session:
        db_result = get_directory_result(img_dir, session)

        status = db_result.status

        if status != Status.PROCESSED:
            logger.warning(f"Processing of directory [{img_dir}] is incomplete. The status is [{status}]")
            return None

        for resource in db_result.resources:
            for db_layer in resource.layers:
                if db_layer.label == layer and db_layer.identifier == identifier:
                    return db_layer.source.path

    # Todo: return dark image of same resolution as input image
    return None


def segment_internal(img_dir, max_colors) -> dict:
    input_files = list_input_files(img_dir)

    if len(input_files) == 0:
        raise Exception(f"No images found in [{img_dir}] directory")

    logger.info(f"Segmenting images in [{img_dir}] directory")

    resources = []

    max_layers = 0

    for input_file in input_files:
        logger.info(f"Segmenting file: [{input_file}]")

        input_file_path = build_path_string(ASSETS_DIR, img_dir, input_file)

        input_image = cv2.imread(input_file_path)

        k = select_optimal_k(input_image, np.array(range(1, max_colors)))

        kmeans = perform_kmeans(input_image, k)

        centers = kmeans.cluster_centers_
        labels = kmeans.labels_

        segmented_image = generate_segmented_image(input_image, centers, labels)

        output_sub_path = build_path_string(img_dir, cleanstr(get_file_name(input_file)))

        output_image_path = build_path_string(OUTPUT_DIR, output_sub_path)

        segmented_file = 'segmented.png'

        segmented_file_path = build_new_file_path(segmented_file, output_image_path)

        cv2.imwrite(segmented_file_path, segmented_image)

        with Session(engine) as session:
            results = session.exec(select(Input).where(Input.file == input_file).order_by(desc(Input.id)))
            data = results.first()

        identifier = get_current_milliseconds_string() if data is None or data.identifier == '' else data.identifier

        layers = []

        for index, center in enumerate(centers):
            image_copy = segmented_image.copy()

            mask = cv2.inRange(image_copy, center, center)

            layer = generate_layer(image_copy, mask)

            layer_file = f"layer_{index + 1}.png"

            layer_file_path = build_new_file_path(layer_file, output_image_path)

            cv2.imwrite(layer_file_path, layer)

            layer = Layer(source=build_source(layer_file_path, layer_file), label='', area=0.0,
                          pixels=compute_pixel_area(mask), identifier=identifier)

            layers.append(layer)

        layers_count = len(layers)

        if layers_count > max_layers:
            max_layers = layers_count

        resource = Resource(original=build_source(input_file_path, input_file),
                            output=build_source(segmented_file_path, segmented_file), layers=layers)

        resources.append(resource)

    return dict(resources=resources, max_layers=max_layers)


def create_labels(img_dir: str, labels: list[str]):
    with Session(engine) as session:
        create_labels_internal(img_dir, labels, session)


def create_labels_internal(img_dir: str, labels: list[str], session: Session):
    for label in labels:
        session.add(Label(directory=img_dir, type=label.upper(), value=label))

    session.commit()


def generate_generic_labels(img_dir, max_layers):
    labels = []

    for i in range(1, max_layers + 1):
        label = f"layer{i}"

        labels.append(label)

    create_labels(img_dir, labels)


def save_labels(img_dir: str, labels: list[str]):
    with Session(engine) as session:
        db_labels = session.exec(select(Label).where(Label.directory == img_dir)).all()

        if len(db_labels) > 0:
            for db_label in db_labels:
                session.delete(db_label)

        db_result = get_directory_result(img_dir, session)

        if db_result is not None:
            reset_labels(db_result, session)

        create_labels_internal(img_dir, labels, session)


def reset_labels(db_result, session):
    for db_resource in db_result.resources:
        for db_layer in db_resource.layers:
            db_layer.label = ''

            session.add(db_layer)

    check_status_and_update(db_result, session)


def area_of_paint_loss():
    # Todo:
    # get_layer_image
    # get_depth_map / apply_ray_trace_on_image_data
    # compute_area_of_paint_loss
    pass
