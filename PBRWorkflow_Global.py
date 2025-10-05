import bpy
from . import PBRGlobalVariables as GV
from . import PBRHelperFunctions as BH


class PBRWORKFLOW_OT_EnvironmentSetup(bpy.types.Operator):
    """Creates the environment structure used by the pbrworkflow addon."""

    bl_idname = "outliner.create_environment"
    bl_label = "PBR Environment"

    @classmethod
    def poll(cls, context):
        return context.scene is not None

    def execute(self, context):
        # create scenes
        srcScene = BH.safeGetScene(GV.SCENE_SOURCE)
        prjScene = BH.safeGetScene(GV.SCENE_PROJECT)
        context.window.scene = srcScene

        # create and link collections in _source
        conceptColl = BH.safeGetCollection(GV.TYPE_CONCEPTS)
        assetsColl = BH.safeGetCollection(GV.TYPE_ASSETS)
        bakeAssetsColl = BH.safeGetCollection(GV.TYPE_BAKE_ASSETS)
        exportAssetsColl = BH.safeGetCollection(GV.TYPE_EXPORT_ASSETS)
        masterColl = bpy.data.scenes[GV.SCENE_SOURCE].collection
        BH.safeLinkCollection(masterColl, conceptColl)
        BH.safeLinkCollection(masterColl, assetsColl)
        BH.safeLinkCollection(masterColl, bakeAssetsColl)
        BH.safeLinkCollection(masterColl, exportAssetsColl)

        textureAtlas1Coll = BH.safeGetCollection(GV.TYPE_TEXTUREATLAS1)
        BH.safeLinkCollection(assetsColl, textureAtlas1Coll)

        bakeAssetsHiColl = BH.safeGetCollection(GV.TYPE_BAKE_ASSETS_HI)
        bakeAssetsLoColl = BH.safeGetCollection(GV.TYPE_BAKE_ASSETS_LO)
        BH.safeLinkCollection(bakeAssetsColl, bakeAssetsHiColl)
        BH.safeLinkCollection(bakeAssetsColl, bakeAssetsLoColl)

        # create and link collections in _project
        libraryColl = BH.safeGetCollection(GV.TYPE_LIBRARY)
        RELEASED_ASSETSColl = BH.safeGetCollection(GV.TYPE_RELEASEDASSETS)
        constructColl = BH.safeGetCollection(GV.TYPE_CONSTRUCTS)
        sceneColl = BH.safeGetCollection(GV.TYPE_SCENE)
        masterColl = bpy.data.scenes[GV.SCENE_PROJECT].collection
        BH.safeLinkCollection(masterColl, libraryColl)
        BH.safeLinkCollection(masterColl, constructColl)
        BH.safeLinkCollection(masterColl, RELEASED_ASSETSColl)
        BH.safeLinkCollection(masterColl, sceneColl)

        linksColl = BH.safeGetCollection(GV.TYPE_LINKS)
        lassetsColl = BH.safeGetCollection(GV.TYPE_LASSETS)
        BH.safeLinkCollection(libraryColl, linksColl)
        BH.safeLinkCollection(libraryColl, lassetsColl)

        consBaseColl = BH.safeGetCollection(GV.TYPE_CONSTRUCT_BASE)
        consAssetColl = BH.safeGetCollection(GV.TYPE_CONSTRUCT_ASSET)
        BH.safeLinkCollection(constructColl, consBaseColl)
        BH.safeLinkCollection(constructColl, consAssetColl)

        return {"FINISHED"}


class updateViewLayers(bpy.types.Operator):
    """Updates the view layers to bprworkflow specific views"""

    bl_idname = "outliner.update_view_layers"
    bl_label = "Update Viewlayers"

    @classmethod
    def poll(cls, context):
        scenes = bpy.data.scenes
        if GV.SCENE_PROJECT not in scenes:
            return False
        if GV.SCENE_SOURCE not in scenes:
            return False
        else:
            return True

    def execute(self, context):
        # view layer creation order is important
        # global active view layer in _scene
        if bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(GV.VIEWLAYER_ALLACTIVE) == -1:
            bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                GV.VIEWLAYER_ALLACTIVE)
        allVL = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[GV.VIEWLAYER_ALLACTIVE].layer_collection

        def iterativeViewColl(viewColl: bpy.types.LayerCollection):
            if len(viewColl.children) != 0:
                for vColl in viewColl.children:
                    iterativeViewColl(vColl)
            else:
                viewColl.exclude = False
        iterativeViewColl(allVL)

        # bake asset view layer generation
        if bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(GV.VIEWLAYER_BAKEASSETS) == -1:
            bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                GV.VIEWLAYER_BAKEASSETS)
        bakeVL = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[GV.VIEWLAYER_BAKEASSETS]

        # visibility bake assets
        for coll in bakeVL.layer_collection.children:
            coll.exclude = True

        for bakeAssetBaseColl in bakeVL.layer_collection.children[
            GV.TYPE_BAKE_ASSETS
        ].children:
            bakeAssetBaseColl.exclude = False

        # lowpoly and highpoly view combined
        if bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(GV.VIEWLAYER_LOWPOLY) == -1:
            bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                GV.VIEWLAYER_LOWPOLY)
        lowVLCombined = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[GV.VIEWLAYER_LOWPOLY]

        if bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(GV.VIEWLAYER_HIGHPOLY) == -1:
            bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                GV.VIEWLAYER_HIGHPOLY)
        highVLCombined = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[GV.VIEWLAYER_HIGHPOLY]

        for coll in lowVLCombined.layer_collection.children:
            coll.exclude = True

        for coll in highVLCombined.layer_collection.children:
            coll.exclude = True

        textureAtlasList = bpy.data.collections[GV.TYPE_ASSETS].children

        for texAtlasMain in textureAtlasList:
            texAtlasName = texAtlasMain.name
            # view layer generation high and lowpoly
            if (
                bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(
                    texAtlasName + GV.VIEWLAYER_HIGHPOLY
                )
                == -1
            ):
                bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                    texAtlasName + GV.VIEWLAYER_HIGHPOLY
                )
            highVL = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[
                texAtlasName + GV.VIEWLAYER_HIGHPOLY
            ]

            if (
                bpy.data.scenes[GV.SCENE_SOURCE].view_layers.find(
                    texAtlasName + GV.VIEWLAYER_LOWPOLY
                )
                == -1
            ):
                bpy.data.scenes[GV.SCENE_SOURCE].view_layers.new(
                    texAtlasName + GV.VIEWLAYER_LOWPOLY
                )
            lowVL = bpy.data.scenes[GV.SCENE_SOURCE].view_layers[
                texAtlasName + GV.VIEWLAYER_LOWPOLY
            ]

            # visibility lowpoly
            for coll in lowVL.layer_collection.children:
                coll.exclude = True

            for assetColl in (
                lowVL.layer_collection.children[GV.TYPE_ASSETS]
                .children[texAtlasName]
                .children
            ):
                for assetBaseColl in assetColl.children:
                    if assetBaseColl.name[-3:] == "_lo":
                        lowVL.layer_collection.collection.children
                        assetBaseColl.exclude = False

            # visibility highpoly
            for coll in highVL.layer_collection.children:
                coll.exclude = True

            for assetColl in (
                highVL.layer_collection.children[GV.TYPE_ASSETS]
                .children[texAtlasName]
                .children
            ):
                for assetBaseColl in assetColl.children:
                    if assetBaseColl.name[-3:] == "_hi":
                        assetBaseColl.exclude = False

            # visibility for combined high and lowpoly view
            for loAssetColl in (
                lowVLCombined.layer_collection.children[GV.TYPE_ASSETS]
                .children[texAtlasName]
                .children
            ):
                for baseLoAssetColl in loAssetColl.children:
                    if baseLoAssetColl.name[-3:] == "_lo":
                        baseLoAssetColl.exclude = False

            for hiAssetColl in (
                highVLCombined.layer_collection.children[GV.TYPE_ASSETS]
                .children[texAtlasName]
                .children
            ):
                for baseHiAssetColl in hiAssetColl.children:
                    if baseHiAssetColl.name[-3:] == "_hi":
                        baseHiAssetColl.exclude = False

        # add view layers for _project scene
        # all
        if bpy.data.scenes[GV.SCENE_PROJECT].view_layers.find(GV.VIEWLAYER_ALLACTIVE) == -1:
            bpy.data.scenes[GV.SCENE_PROJECT].view_layers.new(
                GV.VIEWLAYER_ALLACTIVE)
        allVL = bpy.data.scenes[GV.SCENE_PROJECT].view_layers[GV.VIEWLAYER_ALLACTIVE].layer_collection
        iterativeViewColl(allVL)
        # library
        if bpy.data.scenes[GV.SCENE_PROJECT].view_layers.find(GV.VIEWLAYER_LIBRARY) == -1:
            bpy.data.scenes[GV.SCENE_PROJECT].view_layers.new(
                GV.VIEWLAYER_LIBRARY)
        libraryVL = bpy.data.scenes[GV.SCENE_PROJECT].view_layers[GV.VIEWLAYER_LIBRARY]
        for coll in libraryVL.layer_collection.children:
            coll.exclude = True
        for coll in libraryVL.layer_collection.children[GV.TYPE_LIBRARY].children:
            coll.exclude = False

            # constructs
            if (
                bpy.data.scenes[GV.SCENE_PROJECT].view_layers.find(
                    GV.VIEWLAYER_CONSTRUCT)
                == -1
            ):
                bpy.data.scenes[GV.SCENE_PROJECT].view_layers.new(
                    GV.VIEWLAYER_CONSTRUCT)
        constrVL = bpy.data.scenes[GV.SCENE_PROJECT].view_layers[GV.VIEWLAYER_CONSTRUCT]
        for coll in constrVL.layer_collection.children:
            coll.exclude = True
        for coll in constrVL.layer_collection.children[GV.TYPE_CONSTRUCTS].children:
            coll.exclude = False

            # released assets
        if (
            bpy.data.scenes[GV.SCENE_PROJECT].view_layers.find(
                GV.VIEWLAYER_RELEASEDASSETS)
            == -1
        ):
            bpy.data.scenes[GV.SCENE_PROJECT].view_layers.new(
                GV.VIEWLAYER_RELEASEDASSETS)
        libraryVL = bpy.data.scenes[GV.SCENE_PROJECT].view_layers[
            GV.VIEWLAYER_RELEASEDASSETS
        ]
        for coll in libraryVL.layer_collection.children:
            coll.exclude = True
        for coll in libraryVL.layer_collection.children[GV.TYPE_RELEASEDASSETS].children:
            coll.exclude = False

            # scene assets
        if bpy.data.scenes[GV.SCENE_PROJECT].view_layers.find(GV.VIEWLAYER_SCENE) == -1:
            bpy.data.scenes[GV.SCENE_PROJECT].view_layers.new(
                GV.VIEWLAYER_SCENE)
        libraryVL = bpy.data.scenes[GV.SCENE_PROJECT].view_layers[GV.VIEWLAYER_SCENE]
        for coll in libraryVL.layer_collection.children:
            coll.exclude = True
        for coll in libraryVL.layer_collection.children[GV.TYPE_SCENE].children:
            coll.exclude = False
        libraryVL.layer_collection.children[GV.TYPE_SCENE].exclude = False
        return {"FINISHED"}


class PBRMatSetup(bpy.types.Operator):
    """Create PBR based material using baked texture maps"""

    bl_idname = "material.auto_pbr_mat_setup"
    bl_label = "Setup PBR Shader"

    @classmethod
    def poll(cls, context):
        if context.active_object is None:
            return False
        return context.active_object.active_material is not None

    def execute(self, context):
        activeMat = bpy.context.active_object.active_material

        if activeMat.node_tree.nodes.find("Principled BSDF") != -1:
            principledNode = activeMat.node_tree.nodes["Principled BSDF"]
        else:
            principledNode = activeMat.node_tree.nodes.new(
                "ShaderNodeBsdfPrincipled")
        # print(activeMat.node_tree.nodes.find("Principled BSDF"))
        # create texture nodes
        albedoName = GV.PREFIX_T_ + activeMat.name + GV.SUFFIX_AA
        nodeAlbedo = BH.createShaderNode(
            activeMat, albedoName, "ShaderNodeTexImage", -558, 375)
        maskName = GV.PREFIX_T_ + activeMat.name + GV.SUFFIX_MRAOS
        nodeMask = BH.createShaderNode(
            activeMat, maskName, "ShaderNodeTexImage", -558, 136)
        normalName = GV.PREFIX_T_ + activeMat.name + GV.SUFFIX_N
        nodeNormal = BH.createShaderNode(
            activeMat, normalName, "ShaderNodeTexImage", -558, -410)
        emissiveName = GV.PREFIX_T_ + activeMat.name + GV.SUFFIX_E
        nodeEmissive = BH.createShaderNode(
            activeMat, emissiveName, "ShaderNodeTexImage", -558, -129)

        # additional nodes
        nodeMixAO = BH.createShaderNode(
            activeMat, GV.SHADER_AMBIENT_MIX, "ShaderNodeMixRGB", -203, 254)
        nodeMixAO.inputs[0].default_value = 1
        nodeMixAO.blend_type = "MULTIPLY"

        nodeSeparateMask = BH.createShaderNode(
            activeMat, GV.SHADER_SEPARATE_MASK, "ShaderNodeSeparateRGB", -217, 12)

        nodeNormalMapping = BH.createShaderNode(
            activeMat, GV.SHADER_NORMAL_MAPPING, "ShaderNodeNormalMap", -237, -395)

        # create links
        linkAAtoMix = activeMat.node_tree.links.new(
            nodeAlbedo.outputs[0], nodeMixAO.inputs[1]
        )
        linkMasktoSeparate = activeMat.node_tree.links.new(
            nodeMask.outputs[0], nodeSeparateMask.inputs[0]
        )
        linkNormaltoNormalMap = activeMat.node_tree.links.new(
            nodeNormal.outputs[0], nodeNormalMapping.inputs[1]
        )
        linkSeparateBtoMixAo = activeMat.node_tree.links.new(
            nodeSeparateMask.outputs[2], nodeMixAO.inputs[2]
        )
        linkMixAOtoMain = activeMat.node_tree.links.new(
            nodeMixAO.outputs[0], principledNode.inputs[0]
        )
        linkSepRtoMain = activeMat.node_tree.links.new(
            nodeSeparateMask.outputs[0], principledNode.inputs[4]
        )
        linkSepGtoMain = activeMat.node_tree.links.new(
            nodeSeparateMask.outputs[1], principledNode.inputs[7]
        )
        linkNormalMappingtoMain = activeMat.node_tree.links.new(
            nodeNormalMapping.outputs[0], principledNode.inputs[20]
        )
        linkEmissivetoMain = activeMat.node_tree.links.new(
            nodeEmissive.outputs[0], principledNode.inputs[17]
        )
        return {"FINISHED"}


class autoLoadPBRTextures(bpy.types.Operator):
    """Reloads textures (use if textures have been modified externally)"""

    bl_idname = "material.auto_load_pbr_textures"
    bl_label = "Auto load PBR textures"

    @classmethod
    def poll(cls, context):
        if context.active_object is None:
            return False
        elif context.active_object.type != "MESH":
            return False
        elif len(context.active_object.data.materials) == 0:
            return False
        elif context.active_object.active_material is None:
            return False
        node = context.active_object.active_material.node_tree.nodes.active
        if node is None:
            return False
        elif node.type != "TEX_IMAGE":
            return False
        elif node.image is None:
            return False
        elif node.image.filepath == "":
            return False
        else:
            return True

    def execute(self, context):
        mat = context.active_object.active_material
        matName = context.active_object.active_material.name
        activeNode = context.active_object.active_material.node_tree.nodes.active
        if activeNode.image is None:
            print("There was no image path to find")
            return
        texture = activeNode.image
        filepath = texture.filepath_raw
        filepath = bpy.path.abspath(filepath)
        # make sure to remove actual item from path name idiot
        baseName = bpy.path.basename(filepath)
        filepath = filepath[: -len(baseName)]
        print(filepath)
        pathIterator = BH.paths_IteratorMatch(filepath, matName)
        isForeignNode = True
        for fp in pathIterator:
            loadedImage = bpy.data.images.load(
                filepath + fp, check_existing=True)
            # remove prefix + name
            suffix = fp[2 + len(matName):]
            suffix = suffix[: -len(GV.IMG_DATA_TYPE_PNG)]

            print(suffix)

            if suffix == GV.SUFFIX_AA:
                print(suffix)
                loadedImage.colorspace_settings.name = "sRGB"
                if mat.node_tree.nodes.find(GV.PREFIX_T_ + matName + suffix) != 0:
                    mat.node_tree.nodes[GV.PREFIX_T_ +
                                        matName + suffix].image = loadedImage
                    if activeNode == mat.node_tree.nodes[GV.PREFIX_T_ + matName + suffix]:
                        isForeignNode = False

            if suffix == GV.SUFFIX_MRAOS:
                loadedImage.colorspace_settings.name = "Non-Color"
                print(GV.PREFIX_T_ + matName + suffix)
                print(mat.node_tree.nodes.find(
                    GV.PREFIX_T_ + matName + suffix))
                if mat.node_tree.nodes.find(GV.PREFIX_T_ + matName + suffix) != 0:
                    print("node found")
                    mat.node_tree.nodes[GV.PREFIX_T_ +
                                        matName + suffix].image = loadedImage
                    if activeNode == mat.node_tree.nodes[GV.PREFIX_T_ + matName + suffix]:
                        isForeignNode = False

            if suffix == GV.SUFFIX_E:
                loadedImage.colorspace_settings.name = "sRGB"
                if mat.node_tree.nodes.find(GV.PREFIX_T_ + matName + suffix) != 0:
                    mat.node_tree.nodes[GV.PREFIX_T_ +
                                        matName + suffix].image = loadedImage
                    if activeNode == mat.node_tree.nodes[GV.PREFIX_T_ + matName + suffix]:
                        isForeignNode = False

            if suffix == GV.SUFFIX_N:
                loadedImage.colorspace_settings.name = "Non-Color"
                if mat.node_tree.nodes.find(GV.PREFIX_T_ + matName + suffix) != 0:
                    mat.node_tree.nodes[GV.PREFIX_T_ +
                                        matName + suffix].image = loadedImage
                    if activeNode == mat.node_tree.nodes[GV.PREFIX_T_ + matName + suffix]:
                        isForeignNode = False
        if isForeignNode is True:
            mat.node_tree.nodes.remove(activeNode)
        return {"FINISHED"}


class BatchCreatePBRShaderOperator(bpy.types.Operator):
    """For the selected objects sets up PBR materials and automatically asigns the corresponding textures (based on naming convention)."""
    
    bl_idname = "material.batchcreatepbrshader"
    bl_label = "Batch Asssign PBR Shader"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context: bpy.types.Context):
        selObj = [obj for obj in context.selected_objects if obj.type == "MESH"]
        for obj in selObj:
            context.view_layer.objects.active = obj
            for index, matSlot in enumerate(obj.material_slots):
                mat = matSlot.material
                if bpy.data.images.get(GV.PREFIX_T_ + mat.name + GV.SUFFIX_AA):
                    fittingImage = bpy.data.images[GV.PREFIX_T_ +
                                                   mat.name + GV.SUFFIX_AA]
                elif bpy.data.images.get(GV.PREFIX_T_ + mat.name + GV.SUFFIX_E):
                    fittingImage = bpy.data.images[GV.PREFIX_T_ +
                                                   mat.name + GV.SUFFIX_E]
                elif bpy.data.images.get(GV.PREFIX_T_ + mat.name + GV.SUFFIX_MRAOS):
                    fittingImage = bpy.data.images[GV.PREFIX_T_ +
                                                   mat.name + GV.SUFFIX_MRAOS]
                elif bpy.data.images.get(GV.PREFIX_T_ + mat.name + GV.SUFFIX_N):
                    fittingImage = bpy.data.images[GV.PREFIX_T_ +
                                                   mat.name + GV.SUFFIX_N]
                else:
                    continue
                obj.active_material_index = index
                bpy.ops.material.auto_pbr_mat_setup()
                tempImageNode = BH.createShaderNode(
                    mat, "TmpImageNode", "ShaderNodeTexImage")
                mat.node_tree.nodes.active = tempImageNode
                tempImageNode.image = fittingImage
                bpy.ops.material.auto_load_pbr_textures()

        return {'FINISHED'}
