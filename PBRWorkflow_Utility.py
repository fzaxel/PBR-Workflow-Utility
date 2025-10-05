import bpy
from bpy import context
from . import PBRHelperFunctions as BH
import os
import math


class CustomProperties(bpy.types.PropertyGroup):

    batchImportPath: bpy.props.StringProperty(name="Assets Directory")
    assetType: bpy.props.EnumProperty(
        items=[("fbx", "fbx", ""), ("obj", "obj", "")], name="Object Type"
    )
    textureType: bpy.props.EnumProperty(
        items=[
            ("png", "png", ""),
            ("tga", "tga", ""),
            ("jpg", "jpg", ""),
            ("exr", "exr", ""),
        ],
        name="Texture Type",
    )
    prefixMatch: bpy.props.StringProperty(name="Prefix")
    searchFolderChildren: bpy.props.BoolProperty(name="Sub Directories", default=False)


class AutoSmoothOn(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.turn_on_auto_smooth"
    bl_label = "Auto Smooth"

    @classmethod
    def poll(cls, context):
        return len(context.selected_objects) != 0

    def execute(self, context):
        selectedObj = bpy.context.view_layer.objects.selected
        for selObj in selectedObj:
            if selObj.type != "MESH":
                continue
            selObj.data.use_auto_smooth = True
            selObj.data.auto_smooth_angle = 3.141593
        return {"FINISHED"}


class deselectObjectsByVertexColor(bpy.types.Operator):
    """Tooltip"""

    bl_idname = "object.deselct_object_by_vertex_color"
    bl_label = "Deselect by Vertex Colors"

    @classmethod
    def poll(cls, context):
        return len(context.selected_objects) != 0

    def execute(self, context):
        selectedObjects = bpy.context.view_layer.objects.selected
        for obj in selectedObjects:
            if obj.type != "MESH":
                obj.select_set(False)
                continue
            if obj.data.vertex_colors.active_index == -1:
                obj.select_set(False)
        return {"FINISHED"}


class PBRWORKFLOW_OT_OriginToFloor(bpy.types.Operator):
    bl_idname = "object.origintofloor"
    bl_label = "OriginToFloor"

    @classmethod
    def poll(self, context):
        return len(context.selected_objects) != 0

    def execute(self, context: bpy.types.Context):
        # create copy not reference. alt. list()
        prevCursorLoc = context.scene.cursor.location[:]
        selObjs = context.selected_objects
        for obj in selObjs:
            bpy.ops.object.select_all(False)
            # get local space bounding center floor by adding to obj pivot
            bb = obj.bound_box
            xLoc = (bb[4][0] + bb[0][0]) * 0.5 + obj.location[0]
            yLoc = (bb[2][1] + bb[0][1]) * 0.5 + obj.location[1]
            zLoc = bb[0][2] + obj.location[2]
            context.scene.cursor.location = [xLoc, yLoc, zLoc]
            obj.select_set(True)
            bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        context.scene.cursor.location = prevCursorLoc
        for obj in selObjs:
            obj.select_set(True)
        return {"FINISHED"}


class PBRWORKFLOW_OT_CursorOffsetToWorldCenter(bpy.types.Operator):
    bl_idname = "object.cursoroffsettoworldcenter"
    bl_label = "CursorOffsetToWorldCenter"

    @classmethod
    def poll(self, context):
        return len(context.selected_objects) != 0

    def execute(self, context: bpy.types.Context):
        selObj = context.selected_objects
        cursorLoc = context.scene.cursor.location
        for obj in selObj:
            obj.location -= cursorLoc
        return {"FINISHED"}


class PBRWORKFLOW_OT_CursorOffsetFromActive(bpy.types.Operator):
    bl_idname = "object.cursoroffsetfromactive"
    bl_label = "CursorOffsetFromActive"

    @classmethod
    def poll(self, context):
        return context.active_object

    def execute(self, context: bpy.types.Context):
        selObj = context.selected_objects
        cursorLoc = context.scene.cursor.location
        activeLocation = context.active_object.location
        offset = activeLocation - cursorLoc
        for obj in selObj:
            obj.location -= offset
        return {"FINISHED"}


class PBRWORKFLOW_OT_ModifierMultiEdit(bpy.types.Operator):
    bl_idname = "object.modifiermultiedit"
    bl_label = "Modifier Multi Edit"

    @classmethod
    def poll(self, context):
        if len(context.selected_objects) < 2:
            return False
        elif context.active_object is None:
            return False
        elif context.active_object.modifiers.active is None:
            return False
        return True

    def execute(self, context):
        def copyModifierAttributes(activeMod, mod):
            # https://blender.stackexchange.com/questions/4878/how-to-copy-modifiers-with-attribute-values-from-active-object-to-selected-objec
            # get names of writable properties
            properties = [
                p.identifier for p in activeMod.bl_rna.properties if not p.is_readonly
            ]
            # copy properties to modifier
            for prop in properties:
                setattr(mod, prop, getattr(activeMod, prop))

        activeObj = context.active_object
        selObjects = [
            obj
            for obj in context.selected_objects
            if obj != activeObj and obj.type == activeObj.type
        ]
        activeMod = activeObj.modifiers.active
        # modifiy by name
        for obj in selObjects:
            for mod in obj.modifiers:
                if mod.name == activeMod.name:
                    copyModifierAttributes(activeMod, mod)
        # TODO modify modifier by hierarchy.
        # for example last bevel is usually for support loops
        # but asses if tthis is actually usefull

        return {"FINISHED"}


class PBRWORKFLOW_OT_ShowBooleanOperator(bpy.types.Operator):
    bl_idname = "object.showboolean"
    bl_label = "Show Boolean Modifiers"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            for mod in obj.modifiers:
                if mod.type == "BOOLEAN":
                    mod.show_viewport = True
        return {"FINISHED"}


class PBRWORKFLOW_OT_HideBooleanOperator(bpy.types.Operator):
    bl_idname = "object.hideboolean"
    bl_label = "Hide Boolean Modifiers"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            for mod in obj.modifiers:
                if mod.type == "BOOLEAN":
                    mod.show_viewport = False
        return {"FINISHED"}


class PBRWORKFLOW_OT_ToggleBooleanByObjectOperator(bpy.types.Operator):
    bl_idname = "object.togglebooleanbyobject"
    bl_label = "Toggle Boolean by Object"

    @classmethod
    def poll(self, context):
        if not context.active_object:
            return False
        elif not context.active_object.modifiers:
            return False
        elif context.active_object.modifiers.type != "BOOLEAN":
            return False
        return context.selected_objects

    def execute(self, context):
        boolObj = context.active_object.modifiers.active.object
        modVis = not context.active_object.modifiers.active.show_viewport
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            for mod in obj.modifiers:
                if mod.type == "BOOLEAN":
                    if mod.object == boolObj:
                        mod.show_viewport = modVis
        return {"FINISHED"}


class PBRWORKFLOW_OT_SetBooleanSolverByObject(bpy.types.Operator):
    bl_idname = "object.setbooleansolverbyobject"
    bl_label = "Set Boolean Solver by Object"

    @classmethod
    def poll(self, context):
        if not context.active_object:
            return False
        elif not context.active_object.modifiers:
            return False
        elif context.active_object.modifiers.type != "BOOLEAN":
            return False
        return context.selected_objects

    def execute(self, context):
        boolObj = context.active_object.modifiers.active.object
        solver = context.active_object.modifiers.active.solver
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            for mod in obj.modifiers:
                if mod.type == "BOOLEAN":
                    if mod.object == boolObj:
                        mod.solver = solver
        return {"FINISHED"}


class PBRWORKFLOW_OT_ObjectDisplayTypeToggle(bpy.types.Operator):
    bl_idname = "object.objectdisplaytypetoggle"
    bl_label = "ObjectDisplayTypeToggle"

    @classmethod
    def poll(self, context):
        if not context.active_object:
            return False
        return context.selected_objects

    def execute(self, context):
        visType = context.active_object.display_type
        if visType == "TEXTURED":
            visType = "BOUNDS"
        else:
            visType = "TEXTURED"
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            context.view_layer.objects.active = obj
            obj.display_type = visType
        return {"FINISHED"}


class PBRWORKFLOW_OT_ApplyNonBoolMods(bpy.types.Operator):
    bl_idname = "object.applynonboolmods"
    bl_label = "ApplyNonBoolMods"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context):
        selObjs = context.selected_objects
        for obj in selObjs:
            if obj.type != "MESH":
                continue
            context.view_layer.objects.active = obj
            for mod in obj.modifiers:
                if mod.type == "BOOLEAN":
                    break
                else:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
        return {"FINISHED"}


class PBRWORKFLOW_OT_QuickAssetLink(bpy.types.Operator):
    bl_idname = "object.quicklink"
    bl_label = "Quick Link"

    @classmethod
    def poll(self, context):
        if context.active_object is None:
            return False
        if len(context.selected_objects) == 0:
            return False
        for obj in context.selected_objects:
            if obj.type != "MESH":
                return False
        return True

    def execute(self, context):
        releaseAsset: bpy.types.Object = context.active_object
        # display custom prop if selection size is 1
        if len(context.selected_objects) == 1:
            customProp = releaseAsset.get("RELEASE_LINK")
            if customProp is not None:
                self.report({"INFO"}, "Current Link: " + customProp)
            else:
                self.report({"INFO"}, "No Link established")
            return {"FINISHED"}
        # figure out selection order
        for obj in context.selected_objects:
            if obj == context.active_object:
                continue
            # create custom prop
            # https://blender.stackexchange.com/questions/43785/adding-other-types-of-custom-properties/43786#43786
            obj["RELEASE_LINK"] = context.active_object.name
        return {"FINISHED"}


class PBRWORKFLOW_OT_UpdateQuickAsset(bpy.types.Operator):
    bl_idname = "object.updatequickasset"
    bl_label = "QL Transform"

    @classmethod
    def poll(self, context: bpy.types.Context):
        if len(context.selected_objects) == 0:
            return False
        else:
            return True

    def execute(self, context):
        for releaseAsset in context.selected_objects:
            context.view_layer.objects.active = releaseAsset
            customProp = context.active_object.get("RELEASE_LINK")
            if customProp is None:
                continue
            try:
                linkAsset = bpy.data.objects[releaseAsset["RELEASE_LINK"]]
                releaseAsset.data = linkAsset.data
            except:
                self.report({"ERROR"}, "The Link is Outdated")
                return {"CANCELLED"}
            bpy.ops.object.make_single_user(
                object=True, obdata=True, material=False, animation=False
            )
        return {"FINISHED"}


class PBRWORKFLOW_OT_BatchImportFBX(bpy.types.Operator):
    bl_idname = "object.batchimportobjects"
    bl_label = "batch Import Objects"

    @classmethod
    def poll(self, context):
        return os.path.isdir(context.scene.utilityProps.batchImportPath)

    def execute(self, context):
        path = context.scene.utilityProps.batchImportPath
        assetType = context.scene.utilityProps.assetType
        prefix = context.scene.utilityProps.prefixMatch

        if context.scene.utilityProps.searchFolderChildren == True:
            assetList = BH.multilevel_paths_Iterator(path, assetType)
        else:
            assetList = BH.paths_Iterator(path, assetType)

        if assetType == "fbx":
            for fbx in assetList:
                if bpy.path.basename(fbx).startswith(prefix):
                    bpy.ops.import_scene.fbx(filepath=fbx, use_image_search=False)

        if assetType == "obj":
            for obj in assetList:
                if bpy.path.basename(obj).startswith(prefix):
                    bpy.ops.import_scene.obj(filepath=fbx, use_image_search=False)

        return {"FINISHED"}


class PBRWORKFLOW_OT_BatchImportTextures(bpy.types.Operator):
    bl_idname = "object.batchimporttextures"
    bl_label = "batchImportTextures"

    @classmethod
    def poll(self, context):
        return os.path.isdir(context.scene.utilityProps.batchImportPath)

    def execute(self, context):
        path = context.scene.utilityProps.batchImportPath
        textureType = context.scene.utilityProps.textureType
        prefix = context.scene.utilityProps.prefixMatch
        if context.scene.utilityProps.searchFolderChildren == True:
            images = BH.multilevel_paths_Iterator(path, textureType)
        else:
            images = BH.paths_Iterator(path, textureType)
        for img in images:
            imageName: str = bpy.path.basename(img)
            if not imageName.startswith(prefix):
                continue
            if len(imageName) > len(textureType):
                imageName = imageName[: -len(textureType) - 1]
            BH.loadImage(img, imageName)
            print(imageName)
        return {"FINISHED"}


class PBRWORKFLOW_OT_UnifyDimension(bpy.types.Operator):
    bl_idname = "object.unifydimension"
    bl_label = "UnifyDimension"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context):
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for object in context.selected_objects:
            size = max(object.dimensions[0], object.dimensions[1], object.dimensions[2])
            scale = 1 / size
            object.scale = scale, scale, scale
        return {"FINISHED"}


class PBRWORKFLOW_OT_ReloadTextures(bpy.types.Operator):
    bl_idname = "images.reloadtextures"
    bl_label = "ReloadTextures"

    def execute(self, context):
        for img in bpy.data.images:
            img.reload()
        return {"FINISHED"}


class ScrewStepsByAngle(bpy.types.Operator):
    bl_idname = "object.screwstepsbyangle"
    bl_label = "ScrewStepsByAngle"

    @classmethod
    def poll(self, context):
        return context.selected_objects

    def execute(self, context):
        for obj in context.selected_objects:
            steps = math.degrees(obj.modifiers["Screw"].angle) / 10
            steps = math.ceil(steps)
            steps = int(steps)
            obj.modifiers["Screw"].steps = steps * 2
        return {"FINISHED"}


class SetCurveLengthOperator(bpy.types.Operator):
    bl_idname = "object.setcurvelength"
    bl_label = "SetCurveLength"

    @classmethod
    def poll(self, context):
        if context.active_object:
            return context.active_object.type == "CURVE"
        else:
            return False

    # needs curve tool addon
    def execute(self, context):
        C = bpy.context
        curve = C.active_object
        bpy.ops.object.editmode_toggle()
        bpy.ops.curve.spline_type_set(type="BEZIER")
        bpy.ops.object.editmode_toggle()
        bpy.ops.curvetools.operatorcurvelength()
        bpy.ops.object.editmode_toggle()
        bpy.ops.curve.spline_type_set(type="POLY")
        bpy.ops.object.editmode_toggle()
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.convert(target="CURVE")

        return {"FINISHED"}


class FitArrayToCurveOperator(bpy.types.Operator):
    bl_idname = "object.fitarraytocurve"
    bl_label = "FitArrayToCurve"

    @classmethod
    def poll(self, context):
        return len(context.selected_objects) == 3

    def execute(self, context):
        C = bpy.context
        asset = C.selected_objects[2]
        spline = C.selected_objects[1]
        assetCap = C.selected_objects[0]
        arrayMod = asset.modifiers["Array"]
        arrayMod.count = 0
        assetLen = asset.dimensions[0]
        assetCapLen = assetCap.dimensions[0]
        splineLen = C.scene.curvetools.CurveLength

        count = int(splineLen // assetLen)
        remainder = splineLen % (assetLen)
        if remainder < 2 * assetCapLen:
            count -= 1
        if count == 0:
            asset.scale[0] = splineLen / (assetLen + 2 * assetCapLen)
            arrayMod.count = 1
        else:
            arrayMod.count = count
            asset.scale[0] = splineLen / ((assetLen * count) + 2 * assetCapLen)
        return {"FINISHED"}
