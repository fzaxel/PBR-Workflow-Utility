import bpy
import os
from colorsys import hsv_to_rgb


def safeGetCollection(collectionName: str):
    coll = type(bpy.data.collections)
    if bpy.data.collections.find(collectionName) == -1:
        coll = bpy.data.collections.new(collectionName)
    else:
        coll = bpy.data.collections[collectionName]
    return coll


def safeGetScene(sceneName: str):
    # setup scene
    scene = type(bpy.data.scenes)
    if bpy.data.scenes.find(sceneName) == -1:
        scene = bpy.data.scenes.new(sceneName)
    else:
        scene = bpy.data.scenes[sceneName]
    return scene


def safeLinkCollection(
    parentColl: bpy.types.Collection, linkedColl: bpy.types.Collection
):
    for child in parentColl.children:
        if child.name == linkedColl.name:
            return print("collection already linked")
    parentColl.children.link(linkedColl)


def createShaderNode(mat, name, shaderType, locX=0, locY=0):

    if mat.node_tree.nodes.find(name) != -1:
        node = mat.node_tree.nodes[name]
    else:
        node = mat.node_tree.nodes.new(shaderType)
        node.name = name
    node.location = [locX, locY]
    return node


def paths_IteratorMatch(pathName, matName):
    for fp in os.listdir(pathName):
        if matName in fp:
            yield (fp)


def deleteAllVertsFromActiveObject(activeObject):
    selObj = bpy.context.selected_objects
    bpy.ops.object.select_all(action="DESELECT")
    activeObject.select_set(True)

    bpy.ops.object.editmode_toggle()
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.editmode_toggle()

    bpy.ops.object.select_all(action="DESELECT")
    for sb in selObj:
        sb.select_set(True)


def colorShift(index):
    hueModStep = 10
    satModStep = 3
    hueStep = index % hueModStep
    satStep = (index // hueModStep) % (satModStep)
    valStep = index // (satModStep * hueModStep)

    hue = hueStep / hueModStep
    sat = 1 - (satStep * 0.4)
    val = 1 - (valStep * 0.3)
    print(hue, sat, val)
    return hsv_to_rgb(hue, sat, val)


def safeGetImageLoaded(imagePath: str, imageName: str):
    if bpy.data.images.find(imageName) != -1:
        bpy.data.images.remove(bpy.data.images[imageName])
    img = bpy.data.images.load(imagePath)
    img.name = imageName
    return img


def loadImage(imagePath: str, imageName: str):
    if bpy.data.images.find(imageName) != -1:
        return bpy.data.images[imageName]
    img = bpy.data.images.load(imagePath)
    img.name = imageName
    return img


def multilevel_paths_Iterator(pathName, fileType: str):
    for walk in os.walk(pathName, topdown=True, onerror=None, followlinks=False):
        for filename in walk[2]:
            if filename.endswith("." + fileType) or filename.endswith(
                "." + fileType.upper()
            ):
                yield (walk[0] + "\\" + filename)


def paths_Iterator(pathName, fileType: str):
    for filename in os.listdir(pathName):
        if filename.endswith("." + fileType) or filename.endswith(
            "." + fileType.upper()
        ):
            yield (pathName + "\\" + filename)
