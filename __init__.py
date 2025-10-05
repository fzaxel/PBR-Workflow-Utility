import bpy
from . import PBRWorkflow_Utility
from . import PBRWorkflow_Project
from . import PBRWorkflow_Source
from . import PBRWorkflow_Global
from . import PBRGlobalVariables as GV


bl_info = {
    "name": "PBR Workflow Utility",
    "author": "Alex",
    "version": (1, 0),
    "blender": (2, 90, 0),
    "location": "View3D > Sidebar > My Tools",
    "description": "PBR workflow utilities for asset/texture management and baking",
    "warning": "",
    "doc_url": "",
    "category": "Custom",
}


class MyPBRWorkflowPanel(bpy.types.Panel):
    bl_label = "PBR Workflow"
    bl_idname = "OBJECT_PT_pbr_workflow"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBR Tools"
    bl_context = "objectmode"

    def draw(self, context):
        layout = self.layout

        row = layout.row(align=True)
        row.operator("outliner.create_environment")
        row.operator("outliner.update_view_layers")
        layout.separator()
        layout.separator()

        if context.scene.name == GV.SCENE_SOURCE:
            col = layout.column(align=True)
            col.operator("object.assign_asset")
            col.operator("object.transferbaseasset")
            col.operator("object.removeasset")
            layout.separator()

            col = layout.column(align=True)
            col.operator("object.auto_material_creation")
            colSplit = col.split(align=True)
            colSplit.operator("object.create_lightmapuvs_channel")
            colSplit.operator("object.switch_uv_channel")
            layout.separator()

            row = layout.row(align=True)
            row.operator("outliner.remap_bake_instance_collections")

            layout.separator()
            layout.separator()
            row = layout.row(align=True)
            row.operator("object.check_assets_names")

        if context.scene.name == GV.SCENE_PROJECT:
            row = layout.row(align=True)
            row.operator("view3d.link_internal_assets")
            row.operator("object.update_assets")

            row = layout.row(align=True)
            row.operator("object.add_construct_collections")
            row.operator("object.update_construct")
            layout.separator()

        row = layout.row(align=True)
        row.operator("object.quicklink")
        row.operator("object.updatequickasset")

        col = layout.column(align=True)
        colSplit = col.split(align=True)
        colSplit.operator("material.auto_pbr_mat_setup")
        colSplit.operator("material.auto_load_pbr_textures")
        col.operator("material.batchcreatepbrshader")
        col.operator("images.reloadtextures")


class MyUtilitiesPanel(bpy.types.Panel):

    bl_label = "Utilities"
    bl_idname = "OBJECT_PT_pbr_utilities"
    bl_parent_id = "OBJECT_PT_pbr_workflow"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBR Tools"
    bl_context = "objectmode"

    def draw(self, context):
        layout = self.layout

        row = layout.row(align=True)
        row.operator("object.cursoroffsettoworldcenter")
        row.operator("object.cursoroffsetfromactive")
        col = layout.column()
        col.operator("object.turn_on_auto_smooth")
        col.operator("object.deselct_object_by_vertex_color")
        col.operator("object.origintofloor")
        col = layout.column(align=True)
        col.operator("object.modifiermultiedit")
        col.operator("object.objectdisplaytypetoggle")
        col.operator("object.togglebooleanbyobject")
        col.operator("object.setbooleansolverbyobject")
        col.operator("object.applynonboolmods")
        colSplit = col.split(align=True)
        colSplit.operator("object.showboolean")
        colSplit.operator("object.hideboolean")
        col = layout.column(align=True)
        col.operator("object.unifydimension")

        layout.separator()
        layout.label(text="Batch Ipmort:")

        col = layout.column(align=True)
        splitCol = col.split(align=True)
        splitCol.use_property_split = True
        splitCol.operator("object.batchimportobjects", text="Objects")
        splitCol.operator("object.batchimporttextures", text="Images")
        splitCol.prop(
            context.scene.utilityProps,
            "searchFolderChildren",
            icon="FOLDER_REDIRECT",
            icon_only=True,
        )
        col.use_property_split = False
        col.prop(
            context.scene.utilityProps,
            "batchImportPath",
            icon="FILE_FOLDER",
            icon_only=True,
        )
        col.prop(context.scene.utilityProps, "prefixMatch")
        col.use_property_split = True
        col.prop(context.scene.utilityProps, "assetType")
        col.prop(context.scene.utilityProps, "textureType")


class ExtraStuff(bpy.types.Panel):

    bl_label = "Extra Utilities"
    bl_idname = "OBJECT_PT_extraUtilityScripts"
    bl_parent_id = "OBJECT_PT_pbr_workflow"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "PBR Tools"
    bl_context = "objectmode"

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.operator("object.screwstepsbyangle")
        col.operator("object.setcurvelength")
        col.operator("object.fitarraytocurve")


classes = (
    PBRWorkflow_Utility.AutoSmoothOn,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ModifierMultiEdit,
    PBRWorkflow_Utility.deselectObjectsByVertexColor,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_OriginToFloor,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_CursorOffsetToWorldCenter,
    PBRWorkflow_Global.PBRMatSetup,
    PBRWorkflow_Project.updateAssetsOperator,
    PBRWorkflow_Source.UVChannelSwitch,
    PBRWorkflow_Source.PBRWORKFLOW_OT_TransferBaseAsset,
    PBRWorkflow_Source.PBRWORKFLOW_OT_CheckAssetsNames,
    PBRWorkflow_Source.PBRWORKFLOW_OT_RemoveAsset,
    PBRWorkflow_Project.addConstructAssetCollections,
    PBRWorkflow_Global.autoLoadPBRTextures,
    PBRWorkflow_Source.createLightmapUVsChannel,
    PBRWorkflow_Project.linkInternalAssetsOperator,
    PBRWorkflow_Project.ConstructUpdater,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_QuickAssetLink,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_UpdateQuickAsset,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_UnifyDimension,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_BatchImportFBX,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_BatchImportTextures,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_CursorOffsetFromActive,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ReloadTextures,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ShowBooleanOperator,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_HideBooleanOperator,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ToggleBooleanByObjectOperator,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ObjectDisplayTypeToggle,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_ApplyNonBoolMods,
    PBRWorkflow_Utility.PBRWORKFLOW_OT_SetBooleanSolverByObject,
    PBRWorkflow_Utility.ScrewStepsByAngle,
    PBRWorkflow_Utility.SetCurveLengthOperator,
    PBRWorkflow_Utility.FitArrayToCurveOperator,
    PBRWorkflow_Source.AutoMaterial,
    PBRWorkflow_Source.RemapBakeLayerInstances,
    PBRWorkflow_Source.PBRWORKFLOW_OT_AsignAsset,
    PBRWorkflow_Global.updateViewLayers,
    PBRWorkflow_Global.PBRWORKFLOW_OT_EnvironmentSetup,
    PBRWorkflow_Global.BatchCreatePBRShaderOperator,
    MyPBRWorkflowPanel,  # panel order is important when using children!
    MyUtilitiesPanel,
    PBRWorkflow_Utility.CustomProperties,
    ExtraStuff,
)


def register():
    from bpy.utils import register_class

    for cls in classes:
        register_class(cls)
    bpy.types.Scene.utilityProps = bpy.props.PointerProperty(
        type=PBRWorkflow_Utility.CustomProperties
    )


def unregister():
    from bpy.utils import unregister_class

    for cls in reversed(classes):
        unregister_class(cls)
    del bpy.types.Scene.utilityProps


if __name__ == "__main__":
    register()
