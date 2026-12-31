"""PNG pictures of solids, without a window. Needs vtk, which comes with CadQuery."""

from __future__ import annotations

import os

import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

MARGIN = 245                        # pixels at each side for labels
DARK = (0.17, 0.175, 0.19)          # printed parts are black or dark grey


class Picture:
    def __init__(self, wide: int = 1200, high: int = 1000):
        self.scene = vtk.vtkRenderer()
        self.scene.SetBackground(1, 1, 1)
        self.window = vtk.vtkRenderWindow()
        self.window.SetOffScreenRendering(1)
        self.window.SetMultiSamples(8)
        self.window.SetSize(wide, high)
        self.window.AddRenderer(self.scene)
        kit = vtk.vtkLightKit()
        kit.SetKeyLightIntensity(0.95)
        kit.SetKeyToFillRatio(2.2)
        kit.AddLightsToRenderer(self.scene)
        self.anchors: list[tuple] = []

    def mesh(self, points: np.ndarray, triangles: np.ndarray, colour, opacity: float = 1.0, edges: bool = False) -> None:
        data, at, cells = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
        at.SetData(numpy_to_vtk(np.asarray(points, float), deep=True))
        faces = np.hstack([np.full((len(triangles), 1), 3), np.asarray(triangles)]).astype(np.int64).ravel()
        cells.SetCells(len(triangles), numpy_to_vtkIdTypeArray(faces, deep=True))
        data.SetPoints(at)
        data.SetPolys(cells)
        clean = vtk.vtkCleanPolyData()
        clean.SetInputData(data)
        smooth = vtk.vtkPolyDataNormals()
        smooth.SetInputConnection(clean.GetOutputPort())
        smooth.SetFeatureAngle(30)
        self._actor(smooth, colour, opacity)
        if edges:
            lines = vtk.vtkFeatureEdges()
            lines.SetInputConnection(clean.GetOutputPort())
            lines.SetFeatureAngle(35)
            lines.ManifoldEdgesOff()
            lines.NonManifoldEdgesOff()
            lines.ColoringOff()
            self._actor(lines, tuple(0.45 * c for c in colour) if sum(colour) > 0.9 else (0.42, 0.43, 0.46), opacity)

    def _actor(self, source, colour, opacity: float) -> None:
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(source.GetOutputPort())
        mapper.ScalarVisibilityOff()
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        look = actor.GetProperty()
        look.SetColor(*colour)
        look.SetOpacity(opacity)
        look.SetSpecular(0.18)
        look.SetSpecularPower(18)
        look.SetLineWidth(1.4)
        self.scene.AddActor(actor)

    def solid(self, shape, colour, opacity: float = 1.0, edges: bool = True) -> None:
        points, triangles = shape.tessellate(0.1, 0.2)
        self.mesh(np.array([p.toTuple() for p in points]), np.array(triangles), colour, opacity, edges)

    def label(self, text: str, target, side: str) -> None:
        """A name in the margin at `side` (left or right), with a line to the point `target`."""
        self.anchors.append((text, target, side))

    def save(self, path: str, look_from, up=(0, 0, 1)) -> None:
        eye = self.scene.GetActiveCamera()
        eye.SetFocalPoint(0, 0, 0)
        eye.SetPosition(*look_from)
        eye.SetViewUp(*up)
        eye.SetViewAngle(24)
        self.scene.ResetCamera()
        self._fill(eye)
        self._write_labels()
        self.window.Render()
        shot = vtk.vtkWindowToImageFilter()
        shot.SetInput(self.window)
        shot.ReadFrontBufferOff()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _small(shot, path)
        print(f"{os.path.getsize(path):9d}  {path}")

    def _fill(self, eye) -> None:
        """Makes the model as large as the picture allows; labels need a margin."""
        wide, high = self.window.GetSize()
        side, edge = (MARGIN if self.anchors else 30), 30
        for _ in range(3):
            self.scene.ResetCameraClippingRange()
            self.window.Render()
            shot = vtk.vtkWindowToImageFilter()
            shot.SetInput(self.window)
            shot.ReadFrontBufferOff()
            shot.Update()
            seen = vtk_to_numpy(shot.GetOutput().GetPointData().GetScalars()).reshape(high, wide, -1).min(2) < 250
            rows, columns = np.nonzero(seen.any(1))[0], np.nonzero(seen.any(0))[0]
            y0, y1, x0, x1 = rows[0], rows[-1], columns[0], columns[-1]
            cx, cy = eye.GetWindowCenter()
            grow = min((wide - 2 * side) / (x1 - x0), (high - 2 * edge) / (y1 - y0))
            eye.SetWindowCenter((cx + (x0 + x1 - wide) / wide) * grow, (cy + (y0 + y1 - high) / high) * grow)
            eye.Zoom(grow)
        self.scene.ResetCameraClippingRange()
        self.window.Render()

    def _write_labels(self) -> None:
        wide, high = self.window.GetSize()
        for side in ("left", "right"):
            spots = []
            for text, target, where in self.anchors:
                if where == side:
                    self.scene.SetWorldPoint(*target, 1.0)
                    self.scene.WorldToDisplay()
                    x, y, _ = self.scene.GetDisplayPoint()
                    spots.append((y, x, text))
            spots.sort()
            last = -1e9
            for y, x, text in spots:
                level = max(y, last + 52.0)
                last = level
                edge = MARGIN - 15.0 if side == "left" else wide - MARGIN + 15.0
                self._line((edge, level), (x, y))
                words = vtk.vtkTextActor()
                words.SetInput(text)
                style = words.GetTextProperty()
                style.SetFontSize(25)
                style.SetColor(0.08, 0.08, 0.1)
                style.SetFontFamilyToArial()
                style.SetVerticalJustificationToCentered()
                if side == "left":
                    style.SetJustificationToRight()
                words.SetDisplayPosition(int(edge + (-10 if side == "left" else 10)), int(level))
                self.scene.AddViewProp(words)

    def _line(self, a, b) -> None:
        for size, colour in ((5.0, (1, 1, 1)), (2.0, (0.08, 0.08, 0.1))):          # white round it, so it shows on dark parts
            line = vtk.vtkLineSource()
            line.SetPoint1(*a, 0)
            line.SetPoint2(*b, 0)
            dot = vtk.vtkRegularPolygonSource()
            dot.SetCenter(*b, 0)
            dot.SetRadius(3.0 + size)
            dot.SetNumberOfSides(20)
            for source in (line, dot):
                mapper = vtk.vtkPolyDataMapper2D()
                mapper.SetInputConnection(source.GetOutputPort())
                actor = vtk.vtkActor2D()
                actor.SetMapper(mapper)
                actor.GetProperty().SetColor(*colour)
                actor.GetProperty().SetLineWidth(size)
                self.scene.AddViewProp(actor)


def _small(shot, path: str) -> None:
    """PNG with 256 colours: small enough for the docs."""
    fewer = vtk.vtkImageQuantizeRGBToIndex()
    fewer.SetInputConnection(shot.GetOutputPort())
    fewer.SetNumberOfColors(128)
    fewer.Update()
    image = fewer.GetOutput()
    table = fewer.GetLookupTable()
    table.Build()
    image8 = vtk.vtkImageCast()
    image8.SetInputData(image)
    image8.SetOutputScalarTypeToUnsignedChar()
    writer = vtk.vtkPNGWriter()
    colours = vtk.vtkImageMapToColors()
    colours.SetInputConnection(image8.GetOutputPort())
    colours.SetLookupTable(table)
    colours.SetOutputFormatToRGB()
    writer.SetInputConnection(colours.GetOutputPort())
    writer.SetCompressionLevel(9)
    writer.SetFileName(path)
    writer.Write()
