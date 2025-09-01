from fastapi import FastAPI, File, UploadFile
from fastapi.responses import Response, HTMLResponse, FileResponse

import subprocess
import logging
#import StringIO

import server_utils

logger = logging.getLogger('uvicorn.error')
logger.setLevel(logging.DEBUG)

app = FastAPI()

INSTANT_MESH_CONFIG='instant-mesh-large'

@app.get("/")
async def root():
    content = """
        <head>
        <title>Dimension Inference Server</title>
        </head>
        <body>
        <h1>Dimension Inference Server</h1>
        <h2>Port 8000: MeshAnything</h2>
        </body>
    """
    return HTMLResponse(content)

@app.get("/mesh/new")
async def submit_image_prompt():
    next_meshid = server_utils.get_next_meshid()
    server_utils.create_meshid_dir(next_meshid) #this function needs to be threadsafe!
    return {"meshid":next_meshid}

@app.post("/mesh/upload/{mesh_id}/")
async def submit_image_prompt(mesh_id: int, file: UploadFile):
    print(f"next meshid: {mesh_id}")
    print(f"recieved file with filename {file.filename}")
    path_to_mesh_input = server_utils.get_meshid_input_file_str(mesh_id, file.filename)

    # Save image locally in /database/{meshid}/input/image
    with open(path_to_mesh_input, 'wb') as f:
        f.write(file.file.read())

    output_dir = server_utils.get_mesh_id_output_dir(mesh_id)

    print(f"Running command: ./simplerun.sh {path_to_mesh_input} {output_dir}")
    subprocess.run(["./simplerun.sh", f"{path_to_mesh_input}", f"{output_dir}"])

    return {"meshid":mesh_id}

@app.get("/mesh/status/{mesh_id}/")
async def get_mesh_status(mesh_id: int):
    # Lookup a mesh to see if it exists, doesn't exist, or is in-progress
    mesh_status = server_utils.get_mesh_status(mesh_id, INSTANT_MESH_CONFIG)

    if mesh_status == server_utils.MeshStatus.PROCESSING:
        return {"status":"processing"}
    elif mesh_status == server_utils.MeshStatus.EXISTS:
        return {"status":"exists"}
    else:
        return {"status":"not_exists"}

@app.get("/mesh/get/{mesh_id}/")
async def get_mesh(mesh_id: int):
    #mesh = server_utils.get_instantmesh_mesh_zip(mesh_id, INSTANT_MESH_CONFIG)
    #print(mesh)

    zip_path, zip_filename = server_utils.get_instantmesh_mesh_zip(mesh_id, INSTANT_MESH_CONFIG)

    resp = FileResponse(path=zip_path+".zip", filename=zip_filename+".zip")
    return resp
