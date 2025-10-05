import bpy
from . import PBRGlobalVariables as GV
from . import PBRHelperFunctions as BH


class PBRWORKFLOW_OT_AsignAsset(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.assign_asset"
    bl_label = "Assign Asset"

    @classmethod
    def poll(cls, context):
        asset = context.active_object
        if asset is None:
            return False

        elif context.scene.name != GV.SCENE_SOURCE:
            return False

        texAtlasColls = bpy.data.collections[GV.TYPE_ASSETS].children
        for coll in texAtlasColls:
            for obj in coll.objects:
                if obj == asset:
                    return True
        return False

    def execute(self, context):
        activeObject = context.view_layer.objects.active
        objName = activeObject.name
        parentCollection = activeObject.users_collection[0]

        # create collections
        assetCollection = BH.safeGetCollection(objName)
        assetCollectionBase = BH.safeGetCollection(objName + "_ba")
        assetCollectionHigh = BH.safeGetCollection(objName + "_hi")
        assetCollectionLow = BH.safeGetCollection(objName + "_lo")

        # link collections
        atlas1Collection = context.scene.collection.children[GV.TYPE_ASSETS].children[
            parentCollection.name
        ]

        atlas1Collection.children.link(assetCollection)
        atlas1Collection.children[assetCollection.name].children.link(
            assetCollectionBase
        )
        atlas1Collection.children[assetCollection.name].children.link(
            assetCollectionHigh
        )
        atlas1Collection.children[assetCollection.name].children.link(
            assetCollectionLow
        )

        # parent asset collection
        worldAssetCollection = BH.safeGetCollection(
            GV.TYPE_EXPORT_ASSETS + "_" + objName
        )
        bpy.data.collections[GV.TYPE_EXPORT_ASSETS].children.link(worldAssetCollection)

        # bake collection
        bakeAssetAtlasHi = GV.PREFIX_BAKEASSET_ + parentCollection.name + "_HI"
        bakeAssetAtlasLo = GV.PREFIX_BAKEASSET_ + parentCollection.name + "_LO"
        if bpy.data.collections.find(bakeAssetAtlasLo) == -1:
            bakeAssetCollectionHi = BH.safeGetCollection(bakeAssetAtlasHi)
            bpy.data.collections[GV.TYPE_BAKE_ASSETS_HI].children.link(
                bakeAssetCollectionHi
            )
            bakeAssetCollectionLo = BH.safeGetCollection(bakeAssetAtlasLo)
            bpy.data.collections[GV.TYPE_BAKE_ASSETS_LO].children.link(
                bakeAssetCollectionLo
            )

        # link selected objects to new collection and unlink from others and rename
        selectedObjects = context.view_layer.objects.selected
        for selObj in selectedObjects:
            for userColl in selObj.users_collection:
                userColl.objects.unlink(selObj)
            assetCollectionBase.objects.link(selObj)
            selObj.name = selObj.name + "_base"

        # create empty instances in WORLD ASSETS
        bpy.ops.object.empty_add(type="PLAIN_AXES", align="WORLD", location=(0, 0, 0))
        instanceAsset = context.view_layer.objects.active
        instanceAsset.name = GV.TYPE_EXPORT_ASSETS + "_" + assetCollection.name
        instanceAsset.instance_type = "COLLECTION"
        instanceAsset.instance_collection = bpy.data.collections[
            assetCollectionLow.name
        ]

        for userColl in instanceAsset.users_collection:
            userColl.objects.unlink(instanceAsset)
        worldAssetCollection.objects.link(instanceAsset)

        # create empty instances in BAKE ASSETS
        # find placement
        xCoord = 0.0
        yCoord = 0.0
        offset = 4.0
        rowSize = 4
        bakeAssets = bpy.data.collections[GV.TYPE_BAKE_ASSETS_LO].all_objects

        for obj in bakeAssets:
            if xCoord == obj.location[0] and yCoord == obj.location[1]:
                xCoord += offset
                if xCoord >= (offset * rowSize):
                    xCoord = 0
                    yCoord += offset
            else:
                break
        print(xCoord)
        print(yCoord)
        # create instance high and low empties and move it to collections
        # low
        bpy.ops.object.empty_add(
            type="PLAIN_AXES", align="WORLD", location=(xCoord, yCoord, 0)
        )
        instanceAsset = context.view_layer.objects.active
        instanceAsset.name = "BAKE_LOW_" + assetCollection.name
        for assetColl in instanceAsset.users_collection:
            assetColl.objects.unlink(instanceAsset)
        context.scene.collection.children[GV.TYPE_BAKE_ASSETS].children[
            GV.TYPE_BAKE_ASSETS_LO
        ].children[bakeAssetAtlasLo].objects.link(instanceAsset)
        instanceAsset.instance_type = "COLLECTION"
        instanceAsset.instance_collection = bpy.data.collections[
            assetCollectionLow.name
        ]
        instanceAsset.empty_display_size = 0.2
        # high
        bpy.ops.object.empty_add(
            type="PLAIN_AXES", align="WORLD", location=(xCoord, yCoord, 0)
        )
        instanceAsset = context.view_layer.objects.active
        instanceAsset.name = "BAKE_HI_" + assetCollection.name
        for assetColl in instanceAsset.users_collection:
            assetColl.objects.unlink(instanceAsset)
        context.scene.collection.children[GV.TYPE_BAKE_ASSETS].children[
            GV.TYPE_BAKE_ASSETS_HI
        ].children[bakeAssetAtlasHi].objects.link(instanceAsset)
        instanceAsset.instance_type = "COLLECTION"
        instanceAsset.instance_collection = bpy.data.collections[
            assetCollectionHigh.name
        ]
        instanceAsset.empty_display_size = 0.2
        return {"FINISHED"}


class PBRWORKFLOW_OT_RemoveAsset(bpy.types.Operator):
    bl_idname = "object.removeasset"
    bl_label = "Remove Asset"

    @classmethod
    def poll(self, context: bpy.types.Context):
        activeColl = context.collection
        if activeColl is None:
            return False
        for atlasColl in bpy.data.collections[GV.TYPE_ASSETS].children:
            if activeColl.name in atlasColl.children:
                return True

        return False

    def execute(self, context: bpy.types.Context):
        activeColl = context.collection
        assetName = activeColl.name
        # remove from linked library
        linkColl = bpy.data.collections[GV.TYPE_LINKS]
        linkObj = linkColl.all_objects
        for obj in linkObj:
            if obj.name == "LINK_" + assetName:
                assColl = obj.users_collection[0]
                assColl.objects.unlink(obj)
                if len(assColl.objects) == 0:
                    linkColl.children.unlink(assColl)
        l_assetColl = bpy.data.collections[GV.TYPE_LASSETS]
        lassetObjects = l_assetColl.all_objects
        for obj in lassetObjects:
            if obj.name == GV.PREFIX_L_ASSET_LINK_ + assetName:
                assColl = obj.users_collection[0]
                assColl.objects.unlink(obj)
                if len(assColl.objects) == 0:
                    l_assetColl.children.unlink(assColl)
        # remove from export coll
        exportColl = bpy.data.collections[GV.TYPE_EXPORT_ASSETS]
        exportCollections = exportColl.children
        for coll in exportCollections:
            if coll.name == GV.TYPE_EXPORT_ASSETS + "_" + assetName:
                exportColl.children.unlink(coll)
        # remove from bake
        bakeAssets = bpy.data.collections[GV.TYPE_BAKE_ASSETS].all_objects
        for obj in bakeAssets:
            print(obj.name)
            if obj.instance_type == "COLLECTION":
                print(obj.instance_collection.name)
                if (
                    obj.instance_collection.name == assetName + "_hi"
                    or obj.instance_collection.name == assetName + "_lo"
                ):
                    parentColl = obj.users_collection[0]
                    parentColl.objects.unlink(obj)
        bakeHiColl = bpy.data.collections[GV.TYPE_BAKE_ASSETS_HI]
        bhiColls = bakeHiColl.children
        for coll in bhiColls:
            if len(coll.all_objects) == 0:
                bakeHiColl.children.unlink(coll)
        bakeLoColl = bpy.data.collections[GV.TYPE_BAKE_ASSETS_LO]
        bloColls = bakeLoColl.children
        for coll in bloColls:
            if len(coll.all_objects) == 0:
                bakeLoColl.children.unlink(coll)

        # remove from atlas
        atlasColl = None
        for atsColl in bpy.data.collections[GV.TYPE_ASSETS].children:
            for assetColl in atsColl.children:
                if assetColl == activeColl:
                    atlasColl = atsColl
                    break
        atlasColl.children.unlink(activeColl)
        for x in range(0, 10):
            bpy.ops.outliner.orphans_purge()
        return {"FINISHED"}


class AutoMaterial(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.auto_material_creation"
    bl_label = "Materials: Asset_lo"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        if obj is None:
            return False
        elif obj.type != "MESH":
            return False
        elif obj.users_collection[0].name.endswith(GV.SUFFIX_LO) == False:
            return False
        else:
            return True

    def execute(self, context):
        obj = context.active_object
        # get all object in _lo of right atlas coll again
        atlasColl = None
        for coll in bpy.data.collections[GV.TYPE_ASSETS].children:
            if obj.name in coll.all_objects:
                atlasColl = coll
                break

        materialName = atlasColl.name
        if bpy.data.materials.find(materialName) == -1:
            mat = bpy.data.materials.new(materialName)
            mat.use_nodes = True
        for assetColl in atlasColl.children:
            for coll in assetColl.children:
                if coll.name.endswith(GV.SUFFIX_LO):
                    for lowAsset in coll.all_objects:
                        print(lowAsset.name)
                        if lowAsset.type != "MESH":
                            continue
                        if len(lowAsset.material_slots) != 0:
                            continue
                        mat = bpy.data.materials[materialName]
                        lowAsset.data.materials.append(mat)
        return {"FINISHED"}


class createLightmapUVsChannel(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.create_lightmapuvs_channel"
    bl_label = "Create LightmapUVs Channel for _low Objects"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        if obj is None:
            return False
        elif obj.type != "MESH":
            return False
        elif obj.users_collection[0].name.endswith(GV.SUFFIX_LO) == False:
            return False
        else:
            return True

    def execute(self, context):
        obj = context.active_object
        # get all object in _lo of right atlas coll again
        atlasColl = None
        for coll in bpy.data.collections[GV.TYPE_ASSETS].children:
            if obj.name in coll.all_objects:
                atlasColl = coll
                break
        for assetColl in atlasColl.children:
            for coll in assetColl.children:
                if coll.name.endswith(GV.SUFFIX_LO):
                    for lowAsset in coll.all_objects:
                        if lowAsset.type != "MESH":
                            continue
                        if (
                            lowAsset.data.uv_layers.get(GV.PROP_LIGHTMAPUVS, None)
                            is None
                        ):
                            lowAsset.data.uv_layers.new(name=GV.PROP_LIGHTMAPUVS)
        return {"FINISHED"}


class UVChannelSwitch(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.switch_uv_channel"
    bl_label = "Toggle Lightmap-UVs"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        if obj is None:
            return False
        elif obj.type != "MESH":
            return False
        elif obj.users_collection[0].name.endswith(GV.SUFFIX_LO) == False:
            return False
        elif len(obj.data.uv_layers) < 2:
            return False
        elif obj.data.uv_layers[1].name != GV.PROP_LIGHTMAPUVS:
            return False
        # get all objects in _lo collections from active obj´s atlas coll
        atlasColl = None
        for coll in bpy.data.collections[GV.TYPE_ASSETS].children:
            if obj.name in coll.all_objects:
                atlasColl = coll
                break
        if atlasColl is None:
            return False
        for coll in atlasColl.children:
            if coll.name.endswith(GV.SUFFIX_LO):
                for lowAsset in coll.all_objects:
                    if len(lowAsset.data.uv_layers) < 2:
                        return False
                    elif lowAsset.data.uv_layers[1].name != GV.PROP_LIGHTMAPUVS:
                        return False
        else:
            return True

    def execute(self, context):
        obj = context.active_object
        activeUVChannel = obj.data.uv_layers.active.name
        isLightmapUVsSelected = False
        if activeUVChannel == GV.PROP_LIGHTMAPUVS:
            isLightmapUVsSelected = True
        # get all object in _lo of right atlas coll again
        atlasColl = None
        for coll in bpy.data.collections[GV.TYPE_ASSETS].children:
            if obj.name in coll.all_objects:
                atlasColl = coll
                break
        for assetColl in atlasColl.children:
            for coll in assetColl.children:
                if coll.name.endswith(GV.SUFFIX_LO):
                    for lowAsset in coll.all_objects:
                        if isLightmapUVsSelected:
                            lowAsset.data.uv_layers.active_index = 0
                        else:
                            lowAsset.data.uv_layers.active = lowAsset.data.uv_layers[
                                GV.PROP_LIGHTMAPUVS
                            ]
        return {"FINISHED"}


class RemapBakeLayerInstances(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "outliner.remap_bake_instance_collections"
    bl_label = "Bake Collection Reset"

    @classmethod
    def poll(cls, context):
        return context.scene.name == GV.SCENE_SOURCE

    def execute(self, context):
        highObjs = (
            bpy.data.collections[GV.TYPE_BAKE_ASSETS]
            .children[GV.TYPE_BAKE_ASSETS_HI]
            .all_objects
        )
        lowObjs = (
            bpy.data.collections[GV.TYPE_BAKE_ASSETS]
            .children[GV.TYPE_BAKE_ASSETS_LO]
            .all_objects
        )

        for obj in highObjs:
            if obj.type != "EMPTY" or obj.name[:8] != "BAKE_HI_":
                parentColl = bpy.types.Collection(obj.users_collection[0])
                parentColl.objects.unlink(obj)
                continue
            if obj.name[-4] == ".":
                instanceName = obj.name[:-4]
                instanceName = instanceName[8:] + "_hi"
            else:
                instanceName = obj.name[8:] + "_hi"
            obj.instance_type = "COLLECTION"
            obj.instance_collection = bpy.data.collections[instanceName]

        for obj in lowObjs:
            if obj.type != "EMPTY" or obj.name[:9] != "BAKE_LOW_":
                parentColl = bpy.types.Collection(obj.users_collection[0])
                parentColl.objects.unlink(obj)
                continue
            if obj.name[-4] == ".":
                instanceName = obj.name[:-4]
                instanceName = instanceName[9:] + "_lo"
            else:
                instanceName = obj.name[9:] + "_lo"
            obj.instance_type = "COLLECTION"
            obj.instance_collection = bpy.data.collections[instanceName]
        return {"FINISHED"}


class PBRWORKFLOW_OT_CheckAssetsNames(bpy.types.Operator):
    bl_idname = "object.check_assets_names"
    bl_label = "Name Check"

    @classmethod
    def poll(self, context):
        return len(bpy.data.collections[GV.TYPE_EXPORT_ASSETS].children) != 0

    def execute(self, context: bpy.types.Context):
        for obj in context.selected_objects:
            obj.select_set(False)
        assetColl = context.view_layer.layer_collection.children[GV.TYPE_ASSETS]
        for atlasColl in assetColl.children:
            for assetColl in atlasColl.children:
                for subColl in assetColl.children:
                    subColl.exclude = False
                    if subColl.name.endswith("_ba"):
                        for obj in subColl.collection.all_objects:
                            if obj.name.endswith("_base") is False:
                                obj.select_set(True)
                                self.report(
                                    {"ERROR"},
                                    atlasColl.name
                                    + ": "
                                    + subColl.name
                                    + ": "
                                    + obj.name,
                                )
                    if subColl.name.endswith("_lo"):
                        for obj in subColl.collection.all_objects:
                            if obj.name.endswith("_low") is False:
                                obj.select_set(True)
                                self.report(
                                    {"ERROR"},
                                    atlasColl.name
                                    + ": "
                                    + subColl.name
                                    + ": "
                                    + obj.name,
                                )
                    if subColl.name.endswith("_hi"):
                        for obj in subColl.collection.all_objects:
                            if obj.name.endswith("_high") is False:
                                obj.select_set(True)
                                self.report(
                                    {"ERROR"},
                                    atlasColl.name
                                    + ": "
                                    + subColl.name
                                    + ": "
                                    + obj.name,
                                )

        return {"FINISHED"}


class PBRWORKFLOW_OT_TransferBaseAsset(bpy.types.Operator):
    bl_idname = "object.transferbaseasset"
    bl_label = "transferBaseAsset"

    @classmethod
    def poll(self, context: bpy.types.Context):
        if context.collection is None:
            return False
        elif context.collection.name.endswith("_ba") == False:
            return False
        # test if collections and objects are visible and at least one hi/lo empty
        isEmpty = False
        for atlasColl in context.view_layer.layer_collection.children[
            GV.TYPE_ASSETS
        ].children:
            for assetColl in atlasColl.children:
                for subAssetColl in assetColl.children:
                    if subAssetColl.name[:-3] == context.collection.name[:-3]:
                        if subAssetColl.visible_get() == False:
                            return False
                        for obj in subAssetColl.collection.objects:
                            if obj.visible_get() == False:
                                return False
                        if len(subAssetColl.collection.objects) == 0:
                            isEmpty = True
        return isEmpty

    def execute(self, context: bpy.types.Context):
        # get asset sub colls
        baColl = context.collection
        hiColl = bpy.data.collections[baColl.name[:-3] + "_hi"]
        loColl = bpy.data.collections[baColl.name[:-3] + "_lo"]
        selObjects = baColl.objects
        # create _high assets
        if len(hiColl.objects) == 0:
            bpy.ops.object.select_all(action="DESELECT")
            for obj in selObjects:
                obj.select_set(True)
            bpy.ops.object.duplicate()
            highObjects = context.selected_objects
            for index, obj in enumerate(highObjects):
                if "_base" in obj.name:
                    obj.name = obj.name[: -len("_base.000")] + "_high"
                else:
                    obj.name = obj.name + "_high"
                hiColl.objects.link(obj)
                baColl.objects.unlink(obj)
                bpy.ops.object.select_all(action="DESELECT")
                obj.select_set(True)
                context.view_layer.objects.active = obj
                try:
                    bpy.ops.object.mode_set(mode="VERTEX_PAINT")
                    # TODO get color assigned without add brush set
                    bpy.data.brushes["Add"].color = BH.colorShift(index)
                    print(BH.colorShift(index))
                    bpy.ops.paint.vertex_color_set()
                except:
                    print("unable to assign color to: " + obj.name)
                bpy.ops.object.mode_set(mode="OBJECT")

        # create _low assets
        if len(loColl.objects) == 0:
            # duplication and modifications
            bpy.ops.object.select_all(action="DESELECT")
            for obj in selObjects:
                obj.select_set(True)
            context.view_layer.objects.active = selObjects[0]
            bpy.ops.object.duplicate()
            bpy.ops.object.shade_smooth()
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            try:
                bpy.ops.uv.smart_project(island_margin=0.01)
                bpy.context.area.ui_type = "UV"
                bpy.ops.uv.select_all(action="SELECT")
                bpy.ops.uv.average_islands_scale()
                bpy.ops.uv.pack_islands(margin=0.01)
            except:
                print("UV generation fail")
            bpy.context.area.ui_type = "VIEW_3D"
            bpy.ops.object.mode_set(mode="OBJECT")

            # move to collection
            for obj in context.selected_objects:
                if "_base" in obj.name:
                    obj.name = obj.name[: -len("_base.000")] + "_low"
                else:
                    obj.name = obj.name + "_low"
                baColl.objects.unlink(obj)
                loColl.objects.link(obj)
                if obj.type == "MESH":
                    obj.data.use_auto_smooth = True
                    obj.data.auto_smooth_angle = 3.14159

            # material mod with correct poll
            bpy.ops.object.select_all(action="DESELECT")
            for obj in loColl.objects:
                obj.select_set(True)
            context.view_layer.objects.active = loColl.objects[0]
            bpy.ops.object.auto_material_creation()

        return {"FINISHED"}
