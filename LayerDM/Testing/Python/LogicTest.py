from slicer import (
    vtkMRMLAbstractWidget,
    vtkMRMLInteractionEventData,
    vtkSlicerLayerDMLogic,
    vtkMRMLLayerDMWidgetEventTranslationNode,
)
from vtk import vtkCommand, vtkEvent

from LayerDMTestSupport import ScriptedLoadableModuleTest, create_test_scene


class LogicTest(ScriptedLoadableModuleTest):
    def setUp(self):
        self.singleton_id = "MyTLNodeSingleton"
        self.scene = create_test_scene()
        singleton = self.scene.GetSingletonNode(
            self.singleton_id, "vtkMRMLLayerDMWidgetEventTranslationNode"
        )
        if singleton is not None:
            self.scene.RemoveNode(singleton)

    def test_can_attach_translation_nodes_to_other_nodes(self):
        node = self.scene.AddNewNodeByClass("vtkMRMLModelNode")
        assert node is not None

        tl_node = self.scene.AddNewNodeByClass("vtkMRMLLayerDMWidgetEventTranslationNode")
        assert tl_node is not None

        vtkSlicerLayerDMLogic.SetWidgetEventTranslationNode(node, tl_node)
        assert vtkSlicerLayerDMLogic.GetWidgetEventTranslationNode(node) == tl_node

    def test_can_register_singleton_translation_nodes(self):
        assert (
            vtkSlicerLayerDMLogic.GetWidgetEventTranslationSingleton(self.scene, self.singleton_id) is None
        )
        tl_node = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)
        assert tl_node is not None
        assert isinstance(tl_node, vtkMRMLLayerDMWidgetEventTranslationNode)
        assert not tl_node.GetSaveWithScene()
        assert (
            vtkSlicerLayerDMLogic.GetWidgetEventTranslationSingleton(self.scene, self.singleton_id) == tl_node
        )

    def test_singleton_translation_nodes_are_created_once(self):
        tl_node = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)
        assert (
            vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id) == tl_node
        )

    def test_singleton_translation_nodes_preserve_translations_on_second_create(self):
        tl_node = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)
        tl_node.SetTranslation(
            vtkMRMLAbstractWidget.WidgetStateOnWidget,
            vtkCommand.LeftButtonReleaseEvent,
            vtkMRMLAbstractWidget.WidgetEventPick,
        )

        duplicate = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)

        assert duplicate == tl_node
        assert duplicate.GetNumberOfTranslations() == 1

    def test_can_attach_singleton_tl_node(self):
        node = self.scene.AddNewNodeByClass("vtkMRMLModelNode")
        assert node is not None
        tl_node = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)
        vtkSlicerLayerDMLogic.SetWidgetEventTranslationNode(node, tl_node)
        assert vtkSlicerLayerDMLogic.GetWidgetEventTranslationNode(node) == tl_node

    def test_singleton_tl_node_preserves_translations_on_scene_clear(self):
        tl_node = vtkSlicerLayerDMLogic.CreateWidgetEventTranslationSingleton(self.scene, self.singleton_id)
        tl_node.SetTranslation(
            vtkMRMLAbstractWidget.WidgetStateOnWidget,
            vtkCommand.LeftButtonReleaseEvent,
            vtkMRMLAbstractWidget.WidgetEventPick,
        )

        self.scene.Clear(0)

        cleared_node = self.scene.GetSingletonNode(
            self.singleton_id, "vtkMRMLLayerDMWidgetEventTranslationNode"
        )
        assert cleared_node is not None
        assert cleared_node == tl_node
        assert cleared_node.GetNumberOfTranslations() == 1
        event_data = vtkMRMLInteractionEventData()
        event_data.SetType(vtkCommand.LeftButtonReleaseEvent)
        event_data.SetModifiers(vtkEvent.AnyModifier)
        assert cleared_node.Translate(vtkMRMLAbstractWidget.WidgetStateOnWidget, event_data) == (
            vtkMRMLAbstractWidget.WidgetEventPick
        )
