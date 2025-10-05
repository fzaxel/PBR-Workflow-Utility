import bpy
from . import PBRGlobalVariables as GV
from . import PBRHelperFunctions as BH


class linkInternalAssetsOperator(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "view3d.link_internal_assets"
    bl_label = "Link Internal Assets to _project"

    def execute(self, context):
        # get data
        sourceScene = bpy.data.scenes[GV.SCENE_SOURCE]
        projectScene = bpy.data.scenes[GV.SCENE_PROJECT]
        exportCollection = sourceScene.collection.children[GV.TYPE_EXPORT_ASSETS]
        linksCollection = projectScene.collection.children[GV.TYPE_LIBRARY].children[
            GV.TYPE_LINKS
        ]
        lAssetsCollection = projectScene.collection.children[GV.TYPE_LIBRARY].children[
            GV.TYPE_LASSETS
        ]

        # link objects from _source to _project. check if objects already exists
        selectedCollections = exportCollection.children
        existingObjects = linksCollection.all_objects
        for obj in selectedCollections:
            exists = False
            # check against links objects
            for existingObj in existingObjects:
                if existingObj.name == ("LINK_" + obj.name[14:]):
                    exists = True
                    break
            if exists is False:
                # check if asset obj coll already exists in links
                assetCollName = None

                for atlasColl in bpy.data.collections[GV.TYPE_ASSETS].children:
                    if obj.name[len("EXPORT_ASSETS_") :] in atlasColl.children:
                        assetCollName = "LINK_" + atlasColl.name
                        break

                if linksCollection.children.find(assetCollName) == -1:
                    assetColl = bpy.data.collections.new(assetCollName)
                    linksCollection.children.link(assetColl)
                else:
                    assetColl = bpy.data.collections[assetCollName]
                # create and assign new link
                linkObj = bpy.data.objects.new(("LINK_" + obj.name[14:]), None)
                assetColl.objects.link(linkObj)
                linkObj.instance_type = "COLLECTION"
                projectScene.objects[linkObj.name].instance_collection = (
                    exportCollection.children[obj.name]
                )

        # create intermediate asset in L_ASSETS. check if already exists
        selectedObjects = linksCollection.all_objects
        existingObjects = lAssetsCollection.all_objects
        for obj in selectedObjects:
            exists = False
            for existingObj in existingObjects:
                if existingObj.name == ("L_ASSET_" + obj.name):
                    exists = True
                    break
            if exists is False:
                # check if asset coll already exists in links
                assetCollName2 = (
                    "L_ASSET_" + obj.users_collection[0].name[len("LINK_") :]
                )
                if assetCollName2 not in lAssetsCollection.children:
                    assetColl2 = bpy.data.collections.new(assetCollName2)
                    lAssetsCollection.children.link(assetColl2)
                else:
                    assetColl2 = bpy.data.collections[assetCollName2]
                # create and link L_ASSET obj
                linkedAssetData = bpy.data.meshes.new((obj.name + "_DATA"))
                linkedAsset = bpy.data.objects.new(
                    ("L_ASSET_" + obj.name), linkedAssetData
                )
                assetColl2.objects.link(linkedAsset)
        return {"FINISHED"}


class updateAssetsOperator(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.update_assets"
    bl_label = "Update assets in _project"

    @classmethod
    def poll(cls, context):
        selObjects = context.selected_objects
        for obj in selObjects:
            if obj.users_collection[0].name.startswith("LINK_") is not True:
                return False
            if obj.instance_type != "COLLECTION":
                return False
        return True

    def execute(self, context):
        # update links
        selectedObjects = bpy.context.selected_objects
        if len(selectedObjects) == 0:
            selectedObjects.clear()
            for linkColl in bpy.data.collections[GV.TYPE_LINKS].children:
                for obj in linkColl.objects:
                    selectedObjects.append(obj)
        linkedLayercoll = context.view_layer.layer_collection.children[
            GV.TYPE_LIBRARY
        ].children[GV.TYPE_LASSETS]
        for coll in linkedLayercoll.children:
            coll.exclude = False

        for obj in selectedObjects:
            loName = obj.instance_collection.name[len("EXPORT_ASSETS_") :] + "_lo"
            loAssetColl = bpy.data.collections[loName]
            if len(loAssetColl.objects) == 0:
                continue

            objCollection = obj.instance_collection
            bpy.ops.object.select_all(action="DESELECT")
            bpy.context.view_layer.objects.active = obj
            bpy.data.objects[obj.name].select_set(True)
            bpy.ops.object.mode_set(mode="OBJECT")

            # make collection real and join with linked object
            bpy.ops.object.duplicates_make_real()
            for createdObj in bpy.context.view_layer.objects.selected:
                if createdObj.type == "EMPTY":
                    createdObj.select_set(False)

            bpy.ops.object.make_local(type="SELECT_OBDATA")
            bpy.ops.object.make_single_user(
                object=True, obdata=True, material=False, animation=False
            )
            bpy.context.view_layer.objects.active = (
                bpy.context.view_layer.objects.selected[0]
            )
            bpy.ops.object.convert(target="MESH")

            assetObject = bpy.data.objects["L_ASSET_" + obj.name]
            assetObject.select_set(True)
            bpy.context.view_layer.objects.active = assetObject
            BH.deleteAllVertsFromActiveObject(assetObject)
            bpy.ops.object.join()
            bpy.data.meshes[assetObject.data.name].use_auto_smooth = True
            bpy.data.meshes[assetObject.data.name].auto_smooth_angle = 3.14159

            bpy.ops.object.material_slot_remove_unused()

            bpy.ops.object.select_all(action="DESELECT")

            bpy.context.view_layer.objects.active = obj
            obj.instance_type = "COLLECTION"
            obj.instance_collection = bpy.data.collections[objCollection.name]

            # clean up linked collections
            bpy.ops.object.select_all(action="DESELECT")
            tmpLinksCollObjs = bpy.data.collections["LINKS"].all_objects
            for collObj in tmpLinksCollObjs:
                if collObj.instance_type == "NONE":
                    collObj.select_set(True)
            bpy.ops.object.delete(use_global=False)
        return {"FINISHED"}


class addConstructAssetCollections(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.add_construct_collections"
    bl_label = "Add Construct Asset"

    @classmethod
    def poll(cls, context):
        if context.active_object is None:
            return False
        elif context.active_object.type != "MESH":
            return False
        else:
            return True

    def execute(self, context):
        constructBaseColl = bpy.data.collections[GV.TYPE_CONSTRUCT_BASE]
        constructAssetColl = bpy.data.collections[GV.TYPE_CONSTRUCT_ASSET]

        activeObj = context.active_object
        activeObjName = activeObj.name
        stringlen = len(GV.PREFIX_L_ASSET_LINK_)
        if activeObjName[:stringlen] == GV.PREFIX_L_ASSET_LINK_:
            activeObjName = activeObjName[stringlen:]

        assetConsBaseColl = bpy.data.collections.new(GV.PREFIX_CB_ + activeObjName)
        assetConsAssetColl = bpy.data.collections.new(GV.PREFIX_CA_ + activeObjName)
        constructBaseColl.children.link(assetConsBaseColl)
        constructAssetColl.children.link(assetConsAssetColl)

        bpy.ops.object.duplicate_move_linked()
        activeObj = context.active_object
        selectedObjects = bpy.context.selected_objects
        for selObj in selectedObjects:
            for userColl in selObj.users_collection:
                userColl.objects.unlink(selObj)
            assetConsBaseColl.objects.link(selObj)

        bpy.ops.mesh.primitive_cube_add(
            size=2,
            enter_editmode=False,
            align="WORLD",
            location=(0, 0, 0),
            scale=(1, 1, 1),
        )
        dummyConsAsset = bpy.context.active_object
        dummyConsAsset.name = assetConsAssetColl.name[3:] + GV.SUFFIX_CONSTRUCT
        for userColl in dummyConsAsset.users_collection:
            userColl.objects.unlink(dummyConsAsset)
        assetConsAssetColl.objects.link(dummyConsAsset)
        return {"FINISHED"}


class ConstructUpdater(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.update_construct"
    bl_label = "Update Construct"

    @classmethod
    def poll(cls, context):
        selObjects = context.selected_objects
        if len(selObjects) == 0:
            return False
        for obj in selObjects:
            if obj.users_collection[0].name.startswith(GV.PREFIX_CB_) == False:
                return False
        return True

    def execute(self, context):
        selObjs = context.selected_objects
        constructColl = []
        viewLayerAssetColl = context.view_layer.layer_collection.children[
            GV.TYPE_CONSTRUCTS
        ].children[GV.TYPE_CONSTRUCT_ASSET]

        for obj in selObjs:
            obj.select_set(False)
            coll = obj.users_collection[0]
            if coll.name[:3] != GV.PREFIX_CB_:
                continue
            constructColl.append(coll)

        for consColl in constructColl:
            selectedObjects = consColl.objects
            consCollAsset = bpy.data.collections[GV.PREFIX_CA_ + consColl.name[3:]]
            viewLayerAssetColl.children[consCollAsset.name].exclude = False

            # deselect all to make sure nothing has been added to selection from hidden CA collection
            for selObj in context.selected_objects:
                selObj.select_set(False)
            for selObj in selectedObjects:
                selObj.select_set(True)

            bpy.ops.object.duplicate_move()
            selectedObjects = bpy.context.selected_objects
            for obj in selectedObjects:
                print("selected objects in ca coll:  " + selObj.name)
                consColl.objects.unlink(obj)
                consCollAsset.objects.link(obj)

            bpy.ops.object.duplicates_make_real()
            for createdObj in bpy.context.view_layer.objects.selected:
                if createdObj.type != "MESH":
                    createdObj.select_set(False)

            bpy.ops.object.make_local(type="SELECT_OBDATA")
            bpy.ops.object.make_single_user(
                object=True, obdata=True, material=False, animation=False
            )
            bpy.context.view_layer.objects.active = (
                bpy.context.view_layer.objects.selected[0]
            )
            bpy.ops.object.convert(target="MESH")
            # ignore boolean objects
            for obj in selectedObjects:
                if obj.display_type == "BOUNDS":
                    obj.select_set(False)
            constructObject = bpy.data.objects[consColl.name[3:] + GV.SUFFIX_CONSTRUCT]
            constructObject.select_set(True)
            bpy.context.view_layer.objects.active = constructObject
            BH.deleteAllVertsFromActiveObject(constructObject)
            bpy.ops.object.join()
            # remove boolean cutouts
            bpy.ops.object.select_all(action="DESELECT")
            for obj in consCollAsset.all_objects:
                if obj.display_type == "BOUNDS":
                    obj.select_set(True)
            bpy.ops.object.delete(use_global=False)

            constructObject.select_set(True)
            context.view_layer.objects.active = constructObject
            bpy.data.meshes[constructObject.data.name].use_auto_smooth = True
            bpy.data.meshes[constructObject.data.name].auto_smooth_angle = 3.14159
            bpy.ops.object.material_slot_remove_unused()

            bpy.ops.object.select_all(action="DESELECT")

            # remove non mesh objects
            for obj in consCollAsset.objects:
                if obj.type != "MESH":
                    obj.select_set(True)
                    bpy.ops.object.delete(use_global=False)

        return {"FINISHED"}
