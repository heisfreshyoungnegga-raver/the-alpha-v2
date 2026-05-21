import pytest

from src.vision.grounding import DualVeracityGrounding


class TestDualVeracityGrounding:
    def test_iou_overlapping(self):
        grounding = DualVeracityGrounding()
        iou = grounding._iou([0, 0, 100, 100], [50, 50, 150, 150])
        assert 0.1 < iou < 0.5

    def test_iou_no_overlap(self):
        grounding = DualVeracityGrounding()
        iou = grounding._iou([0, 0, 10, 10], [100, 100, 200, 200])
        assert iou == 0.0

    def test_iou_identical(self):
        grounding = DualVeracityGrounding()
        iou = grounding._iou([0, 0, 100, 100], [0, 0, 100, 100])
        assert iou == 1.0

    @pytest.mark.asyncio
    async def test_fuse_empty(self):
        grounding = DualVeracityGrounding()
        fused = await grounding.fuse([], None)
        assert fused == []
