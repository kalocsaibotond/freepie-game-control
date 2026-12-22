# -*- coding: utf-8 -*-
"""
This module is designed to facilitate the control of pc based video games via
extra automatisation on the game control inputs.
It is primarily written for FreePIE and VJoy, however, it is compatible with
any python based PIE and virtual joystick emulator because it does not contain
any FreePIE and VJoy related functions, keywords.
It runs on python and ironpython on Windows.
Some features might not work for Linux.

Currently it is tailored for budget aircraft simulator gaming.

@author: Botond Kalocsai
"""

__version__ = "1.0.0"


import math
import copy
import importlib
import ctypes

# Basic mathematical functions

debugRectangle = [[0, 0], [0, 2], [2, 2], [2, 0]]


def clippedReLU(x, ceiling=float("inf")):
    """
    This function is basically a relU function but with an upper clipping.

    Parameters
    ----------
    x : float
        The value on which we want to evaluate the function.
    ceiling : float
        The value of upper clipping. For values that are larger then this
        the function will return this.

    Returns
    -------
    float
        Range value.

    """
    if x < 0:
        return 0
    elif ceiling >= x >= 0:
        return x
    else:
        return ceiling


def sigmoid(x):
    """
    Tanh implementation of sigmoid funciton.

    Parameters
    ----------
    x : float
        Domain value on which we want to evaluate the function.

    Returns
    -------
    float
        Range value.

    """
    return (1 + math.tanh(x)) / 2


def ellipsePolygonChain(parametres, semiAxes=[1, 1], rotation=0, translation=[0, 0]):
    """
    This function generate points of an ellipse using the standard
    parametrised representation of the ellipse.

    Parameters
    ----------
    parametres : list-like of floats
        Parametre values of the ellipse.
    semiAxes : list-like of two floats, optional
        Semi axes of the ellipse.
        The default is [1, 1].
    rotation : float, optional
        Rotation of the ellipse from the standard orientation.
        The default is 0.
    translation : list-like of two floats, optional
        Translation of the ellipse from the origo.
        The default is [0, 0].

    Returns
    -------
    list
        The points of the ellipse.

    """
    return [
        [
            semiAxes[0] * math.sin(parametre) * math.cos(rotation)
            - semiAxes[1] * math.cos(parametre) * math.sin(rotation)
            + translation[0],
            semiAxes[0] * math.sin(parametre) * math.sin(rotation)
            + semiAxes[1] * math.cos(parametre) * math.cos(rotation)
            + translation[0],
        ]
        for parametre in parametres
    ]


def parabolaPolygonChain(parametres, heightScale=1, rotation=0, translation=[0, 0]):
    """
    This function generate points of an parabola using the standard
    parametrised representation of the parabola.

    Parameters
    ----------
    parametres : list-like of floats
        Parametre values of the parabola.
    heightScale : float, optional
        Height scaling factor of the parabola.
        The default is 1.
    rotation : TYPE, optional
        DESCRIPTION. The default is 0.
    translation : TYPE, optional
        DESCRIPTION. The default is [0, 0].

    Returns
    -------
    rotation : float, optional
        Rotation of the parabola from the standard orientation.
        The default is 0.
    translation : list-like of two floats, optional
        Translation of the parabola from the origo.
        The default is [0, 0].

    Returns
    -------
    list
        The points of the parabola.

    """
    return [
        [
            parametre * math.cos(rotation)
            - heightScale * parametre**2 * math.sin(rotation)
            + translation[0],
            parametre * math.sin(rotation)
            + heightScale * parametre**2 * math.cos(rotation)
            + translation[0],
        ]
        for parametre in parametres
    ]


def hyperbolaPolygonChain(parametres, semiAxes=[1, 1], rotation=0, translation=[0, 0]):
    """
    This function generate points of an ellipse using the standard
    parametrised representation of the hyperbola.

    Parameters
    ----------
    parametres : list-like of floats
        Parametre values of the hyperbola.
    semiAxes : list-like of two floats, optional
        Semi axes of the hyperbola.
        The default is [1, 1].
    rotation : float, optional
        Rotation of the hyperbola from the standard orientation.
        The default is 0.
    translation : list-like of two floats, optional
        Translation of the hyperbola from the origo.
        The default is [0, 0].

    Returns
    -------
    list
        The points of the hyperbola.

    """
    return [
        [
            semiAxes[0] * math.tan(parametre) * math.cos(rotation)
            - semiAxes[1] / math.cos(parametre) * math.sin(rotation)
            + translation[0],
            semiAxes[0] * math.tan(parametre) * math.sin(rotation)
            + semiAxes[1] / math.cos(parametre) * math.cos(rotation)
            + +translation[0],
        ]
        for parametre in parametres
    ]


def pointLineSegmentDistance(point, endpoint1, endpoint2):
    """
    This function calculates the distance between a point and a
    line segment designated by its two endpoints.
    It implements the standard definition of set distances.

    Parameters
    ----------
    point : list-like of floats
        The coordinate of the point.
    endpoint1 : list-like of floats
        The coordinate of the first endpoint of the line segment.
    endpoint2 : list-like of floats
        The coordinate of the second endpoint of the line segment.

    Returns
    -------
    float
        Point distance from the line segment.
    float
        Point distance vector from the closes point of the line segment.

    """
    endpoint1Endpoint2Vector = [p - q for p, q in zip(endpoint2, endpoint1)]
    endpoint1PointVector = [p - q for p, q in zip(point, endpoint1)]
    endpoint2PointVector = [p - q for p, q in zip(point, endpoint2)]
    if sum(p * q for p, q in zip(endpoint1PointVector, endpoint1Endpoint2Vector)) <= 0:
        return (
            math.sqrt(sum(p**2 for p in endpoint1PointVector)),
            endpoint1PointVector,
        )
    elif (
        sum(p * -q for p, q in zip(endpoint2PointVector, endpoint1Endpoint2Vector)) <= 0
    ):
        return (
            math.sqrt(sum(p**2 for p in endpoint2PointVector)),
            endpoint2PointVector,
        )
    else:
        endpoint1Endpoint2VectorLength = math.sqrt(
            sum(p**2 for p in endpoint1Endpoint2Vector)
        )
        endpoint1PointSegmentParallelComponentVectorLength = sum(
            p * q / endpoint1Endpoint2VectorLength
            for p, q in zip(endpoint1PointVector, endpoint1Endpoint2Vector)
        )
        endpoint1PointSegmentParallelComponentVector = [
            endpoint1PointSegmentParallelComponentVectorLength
            * p
            / endpoint1Endpoint2VectorLength
            for p in endpoint1Endpoint2Vector
        ]
        endpoint1PointSegmentOrtogonalComponentVector = [
            p - q
            for p, q in zip(
                endpoint1PointVector, endpoint1PointSegmentParallelComponentVector
            )
        ]
        return (
            math.sqrt(sum(p**2 for p in endpoint1PointSegmentOrtogonalComponentVector)),
            endpoint1PointSegmentOrtogonalComponentVector,
        )


def pointPolygonWindingNumber(point, polygon):
    """
    This function returns the winding number of a polygon around a point.

    Implemented algoritmh:
    Reference:
        David G. Alciatore: A winding Number and a Point-in-Polygon Algoritmh
        https://www.engr.colostate.edu/~dga/documents/papers/point_in_polygon.pdf

    Parameters
    ----------
    point : list-like of two floats
        The point for which we want to calculate the winding number.
    polygon : list-like of list-likes of two floats
        The polygon designated by its points.

    Returns
    -------
    int
        Winding number of polygon around the point.

    """
    polygon = [(vertex[0] - point[0], vertex[1] - point[1]) for vertex in polygon]
    w = 0

    polygonWithEndPoint = polygon + [polygon[0]]
    for i in range(len(polygon)):
        if (polygonWithEndPoint[i][1] * polygonWithEndPoint[i + 1][1]) < 0:
            r = polygonWithEndPoint[i][0] + polygonWithEndPoint[i][1] * (
                polygonWithEndPoint[i + 1][0] - polygonWithEndPoint[i][0]
            ) / (polygonWithEndPoint[i][1] - polygonWithEndPoint[i + 1][1])
            if r > 0:
                if polygonWithEndPoint[i][1] < 0:
                    w += 1
                else:
                    w -= 1
        elif polygonWithEndPoint[i][1] == 0 and polygonWithEndPoint[i][0] > 0:
            if polygonWithEndPoint[i + 1][1] > 0:
                w += 1 / 2
            else:
                w -= 1 / 2
        elif polygonWithEndPoint[i + 1][1] == 0 and polygonWithEndPoint[i + 1][0] > 0:
            if polygonWithEndPoint[i][1] < 0:
                w += 1 / 2
            else:
                w -= 1 / 2
    return int(w)


def pointMultiPolygonDistance(point, multiPolygon):
    """
    This function calculates the distance between a point and a
    multipolygon designated by its vertices.
    It implements the standard definition of set distances.

    Parameters
    ----------
    point : list-like of two floats
        The point for which we want to calculate the distance for.
    multiPolygon : list-like of list-likes of list-likes of two floats
        The multipolygon.

    Returns
    -------
    float
        The distance between the point and the multipolygon i. e. the
        distance between the closest segment to the point and the point.
        It is negative if the point is within the multipolygon.
    closestLineSegmentDistanceVector : list-like of two floats
        The distance vector between the point and the closest
        multipolygon point i. e. the distance vector between the
        closest segment point and the point.
    closestPolygonIndex : unsigned integer
        The index of the closest constituent polygon of the multipolygon to
        the point.
    closestLineSegmentIndex : unsigned integer
        The index of the closest constituent line segment of the
        closest constituent polygon of the multipolygon to the point.

    """
    # If a polygon is given for a multipolygon the convert it to mulitpolygon.
    if not callable(getattr(multiPolygon[0][0], "__getitem__", None)):
        multiPolygon = [multiPolygon]

    polygonIndicesWithNonzeroWindingNumbers = [
        polygonIndex
        for polygonIndex in range(len(multiPolygon))
        if pointPolygonWindingNumber(point, multiPolygon[polygonIndex]) != 0
    ]
    if len(polygonIndicesWithNonzeroWindingNumbers) > 0:
        closestLineSegmentDistance = float("inf")
        closestLineSegmentDistanceVector = [float("nan"), float("nan")]
        closestPolygonIndex = 0
        closestLineSegmentIndex = 0

        for polygonIndex in polygonIndicesWithNonzeroWindingNumbers:
            polygonWithEndPoint = multiPolygon[polygonIndex] + [
                multiPolygon[polygonIndex][0]
            ]

            for lineSegmentIndex in range(len(polygonWithEndPoint) - 1):
                (lineSegmentDistance, lineSegmentDistanceVector) = (
                    pointLineSegmentDistance(
                        point,
                        polygonWithEndPoint[lineSegmentIndex],
                        polygonWithEndPoint[lineSegmentIndex + 1],
                    )
                )
                if closestLineSegmentDistance > lineSegmentDistance:
                    closestLineSegmentDistance = lineSegmentDistance
                    closestLineSegmentDistanceVector = lineSegmentDistanceVector
                    closestPolygonIndex = polygonIndex
                    closestLineSegmentIndex = lineSegmentIndex
        return (
            -closestLineSegmentDistance,
            closestLineSegmentDistanceVector,
            closestPolygonIndex,
            closestLineSegmentIndex,
        )
    else:
        closestLineSegmentDistance = float("inf")
        closestLineSegmentDistanceVector = [float("nan"), float("nan")]
        closestPolygonIndex = 0
        closestLineSegmentIndex = 0

        for polygonIndex in range(len(multiPolygon)):
            polygonWithEndPoint = multiPolygon[polygonIndex] + [
                multiPolygon[polygonIndex][0]
            ]

            for lineSegmentIndex in range(len(polygonWithEndPoint) - 1):
                (lineSegmentDistance, lineSegmentDistanceVector) = (
                    pointLineSegmentDistance(
                        point,
                        polygonWithEndPoint[lineSegmentIndex],
                        polygonWithEndPoint[lineSegmentIndex + 1],
                    )
                )
                if closestLineSegmentDistance > lineSegmentDistance:
                    closestLineSegmentDistance = lineSegmentDistance
                    closestLineSegmentDistanceVector = lineSegmentDistanceVector
                    closestPolygonIndex = polygonIndex
                    closestLineSegmentIndex = lineSegmentIndex
        return (
            closestLineSegmentDistance,
            closestLineSegmentDistanceVector,
            closestPolygonIndex,
            closestLineSegmentIndex,
        )


def multiPolygonSmoothStepFunction(
    x,
    y,
    multiPolygon,
    transitionOffset=0,
    transitionSmoothness=0,
    transitionFunction=lambda x: 1 if x >= 0 else 0,
):
    """
    This function implements a multi polygon (one) step function on a
    two dimensional euclidean space.
    The transition of the edges of the multipolygon can be
    specified for each edge. The transition happens the following way:
    transitionFunction(
        (point_multipolygon_distance - transitionOffset) /
        transitionSmoothness
    )
    The implementation of this function utilises the pointMultiPolygonDistance
    function to calculate the point_multipolygon_distance.
    The height of the step can be controlled either by the transition functions
    or by multiplying the returned value with a desired factor.


    Parameters
    ----------
    x : float
        x coordinate.
    y : float
        y coordinate.
    multiPolygon : list-like of list-likes of list-likes of two floats
        The multipolygon step which is designated by the vertices of the
        multipolygon.
    transitionOffset : list-like of list-likes of floats, float, optional
        The offset of transition for each edges.
        The default is 0.
    transitionSmoothness : list-like of list-likes of floats, float, optional
        The smoothness of transition for each edges. If offset is 0 then it is
        it is assumed to be 1.
        The default is 0.
    transitionFunction : list-like of list-likes of functions,
                         function, optional
        The transition founction for each edges. These functions are ought
        to be monotonic increasing.
        The default is lambda x: 1 if x >= 0 else 0.

    Returns
    -------
    float
        The return value of the defined step function.

    """
    (
        closestLineSegmentDistance,
        closestLineSegmentDistanceVector,
        closestPolygonIndex,
        closestLineSegmentIndex,
    ) = pointMultiPolygonDistance((x, y), multiPolygon)
    # verticeNumbers = [len(polygon) for polygon in multiPolygon]
    if callable(getattr(transitionOffset, "__getitem__", None)):
        if callable(
            getattr(transitionOffset[closestPolygonIndex], "__getitem__", None)
        ):
            to = transitionOffset[closestPolygonIndex][closestLineSegmentIndex]
        else:
            to = transitionOffset[closestPolygonIndex]
    else:
        to = transitionOffset

    if callable(getattr(transitionSmoothness, "__getitem__", None)):
        if callable(
            getattr(transitionSmoothness[closestPolygonIndex], "__getitem__", None)
        ):
            ts = transitionSmoothness[closestPolygonIndex][closestLineSegmentIndex]
        else:
            ts = transitionSmoothness[closestPolygonIndex]
    else:
        ts = transitionSmoothness

    if callable(getattr(transitionFunction, "__getitem__", None)):
        if callable(
            getattr(transitionFunction[closestPolygonIndex], "__getitem__", None)
        ):
            tf = transitionFunction[closestPolygonIndex][closestLineSegmentIndex]
        else:
            tf = transitionFunction[closestPolygonIndex]
    else:
        tf = transitionFunction

    if ts != 0:
        return tf((-closestLineSegmentDistance - to) / ts)
    else:
        return 1 if -closestLineSegmentDistance - to >= 0 else 0


def multiPolygonsNDimSmoothStaircaseFunction(
    x,
    y,
    multiPolygons,
    stepVectors,
    transitionOffsets=0,
    transitionSmoothnesses=0,
    transitionFunctions=lambda x: 1 if x >= 0 else 0,
):
    """
    This function implements general multipolygon staircase function that maps
    the points of a two dimensional euclidean space to an N dimensional
    euclidean space. It uses the multiPolygonSmoothStepFunction function
    for the implementation.

    Parameters
    ----------
    x : float
        X coordinate.
    y : float
        y coordinate.
    multiPolygons : list-like of list-likes of list-likes of
                    list-likes of two floats
        The multipolygon steps which is designated by the vertices of the
        multipolygons.
    stepVectors : list-like of list-likes of N floats
        The step "height" vectors that are associated by each multipolygon.
    transitionOffsets : list-like of list-likes of list-likes of floats,
                        float, optional
        The offset of transition for each edges.
        The default is 0.
    transitionSmoothnesses : list-like of list-likes of list-likes of floats,
                             float, optional
        The smoothness of transition for each edges. If offset is 0 then it is
        it is assumed to be 1.
        The default is 0.
    transitionFunctions : list-like of list-likes of list-likes of functions,
                          function, optional
        The transition function for each edges. These functions are ought
        to be monotonic increasing.
        The default is lambda x: 1 if x >= 0 else 0.

    Returns
    -------
    resultVector : list-like of floats
        The linear combination of the step "height" vectors contained in the
        stepVectors argument where the coefficients
        are given by the multiPolygonSmoothStepFunction function using the
        associated multipolygons.

    """
    dim = len(stepVectors[0])
    resultVector = [0] * dim
    for multiPolygonIndex in range(len(multiPolygons)):
        to = (
            transitionOffsets[multiPolygonIndex]
            if callable(getattr(transitionOffsets, "__getitem__", None))
            else transitionOffsets
        )
        ts = (
            transitionSmoothnesses[multiPolygonIndex]
            if callable(getattr(transitionSmoothnesses, "__getitem__", None))
            else transitionSmoothnesses
        )
        tf = (
            transitionFunctions[multiPolygonIndex]
            if callable(getattr(transitionFunctions, "__getitem__", None))
            else transitionFunctions
        )
        transitionValue = multiPolygonSmoothStepFunction(
            x,
            y,
            multiPolygons[multiPolygonIndex],
            transitionOffset=to,
            transitionSmoothness=ts,
            transitionFunction=tf,
        )
        for componentIndex in range(dim):
            resultVector[componentIndex] += (
                transitionValue * stepVectors[multiPolygonIndex][componentIndex]
            )
    return resultVector


def multiPolygonsRegularization(multiPolygons):
    """
    This function regularizes irregular multipolygon list input, i. e.
    tryies to create a valid multipolygon list, which is a
    list-like of list-like of list-like of list-like of two floats.
    It regularises by nesting parts of the input into list properly.

    Parameters
    ----------
    multiPolygons : nested lists of list-likes of two floats
        The irregular multipolygon list input.

    Returns
    -------
    regularizedMultiPolygons : list-like of list-likes of list-likes of
                               list-likes of two floats
        This is the attempted regularised multipolygon list.

    """
    multiPolygonsCopy = copy.deepcopy(multiPolygons)
    if not callable(getattr(multiPolygonsCopy[0][0], "__getitem__", None)):
        multiPolygonsCopy = [multiPolygonsCopy]

    regularizedMultiPolygons = []
    for multiPolygonIndex in range(len(multiPolygonsCopy)):
        if callable(
            getattr(multiPolygonsCopy[multiPolygonIndex][0][0], "__getitem__", None)
        ):
            regularizedMultiPolygons.append(multiPolygonsCopy[multiPolygonIndex])
        else:
            regularizedMultiPolygons.append([multiPolygonsCopy[multiPolygonIndex]])
    return regularizedMultiPolygons


def multiPolygonsVertexEdgePropertyRegularization(
    regularizedMultiPolygons, multiPolygonsEdgeProperty
):
    """
    This function tries to regularise the property associated for each vertex /
    edge based on a regularised multipolygon list.
    Using the regularised multipolygon list it tries to create a
    list-like of list-likes of list-likes of anynon-list-like class
    that entails a property.
    The nested list lengths correspond to the nested list lengths of the
    regularised multipolygon list.

    Parameters
    ----------
    regularizedMultiPolygons : list-like of list-likes of list-likes of
                               list-likes of two floats
        The regularised multipolygon list.
    multiPolygonsEdgeProperty : nested lists of any non-list-like type
        DESCRIPTION.

    Raises
    ------
    IndexError
        It happens if the given number edge / vertex properties does not
        correspond unambigiously to an edge / vertex. It happens if more
        property is given thenm multipolygons / polygons / edges / vertices.

    Returns
    -------
    regularizedMultiPolygonsEdgeProperty : list-like of list-likes of
                                           list-likes of any non-list-like type
       The regularised edge / property nested lists.

    """
    multiPolygonsEdgePropertyCopy = copy.deepcopy(multiPolygonsEdgeProperty)
    if callable(getattr(multiPolygonsEdgePropertyCopy, "__getitem__", None)):
        regularizedMultiPolygonsEdgeProperty = []
        for multiPolygonIndex in range(len(multiPolygonsEdgePropertyCopy)):
            # multiPolygon level
            if callable(
                getattr(
                    multiPolygonsEdgePropertyCopy[multiPolygonIndex],
                    "__getitem__",
                    None,
                )
            ):
                puffer = []
                for polygonIndex in range(
                    len(multiPolygonsEdgePropertyCopy[multiPolygonIndex])
                ):
                    # polygon level
                    if callable(
                        getattr(
                            multiPolygonsEdgePropertyCopy[multiPolygonIndex][
                                polygonIndex
                            ],
                            "__getitem__",
                            None,
                        )
                    ):
                        puffer.append(
                            multiPolygonsEdgePropertyCopy[multiPolygonIndex][
                                polygonIndex
                            ]
                        )
                        if len(
                            multiPolygonsEdgePropertyCopy[multiPolygonIndex][
                                polygonIndex
                            ]
                        ) != len(
                            regularizedMultiPolygons[multiPolygonIndex][polygonIndex]
                        ):
                            raise IndexError(
                                "The number edge properties "
                                + "does not matches the number of edges!\n"
                                + "multiPolygonIndex: %s, " % multiPolygonIndex
                                + "polygonIndex: %s," % polygonIndex
                            )
                    else:
                        puffer.append(
                            [
                                multiPolygonsEdgePropertyCopy[multiPolygonIndex][
                                    polygonIndex
                                ]
                            ]
                            * len(
                                regularizedMultiPolygons[multiPolygonIndex][
                                    polygonIndex
                                ]
                            )
                        )
                regularizedMultiPolygonsEdgeProperty.append(puffer)
            else:
                regularizedMultiPolygonsEdgeProperty.append(
                    [
                        len(polygon)
                        * [multiPolygonsEdgePropertyCopy[multiPolygonIndex]]
                        for polygon in regularizedMultiPolygons[multiPolygonIndex]
                    ]
                )
    else:
        regularizedMultiPolygonsEdgeProperty = [
            [len(polygon) * [multiPolygonsEdgePropertyCopy] for polygon in multiPolygon]
            for multiPolygon in regularizedMultiPolygons
        ]
    return regularizedMultiPolygonsEdgeProperty


def twoOpenLineSegmentIntersection2D(
    lineSegment1Start, lineSegment1End, lineSegment2Start, lineSegment2End
):
    """
    This function calculates the intersection of two open line segments, that
    are designated by two endpoints, if there is intersection. The endpoints
    of the segments are not element of the sets of the segments because of
    the openness.

    Implemented algoritmh:
    https://en.wikipedia.org/wiki/Line–line_intersection#Given_two_points_on_each_line_segment

    Parameters
    ----------
    lineSegment1Start : list-like of two floats
        The first end point of the first segment.
    lineSegment1End : list-like of two floats
        The second end point of the first segment.
    lineSegment2Start : list-like of two floats
        The first end point of the second segment.
    lineSegment2End : list-like of two floats
        The second end point of the second segment.

    Returns
    -------
    list of two floats or NoneType
        The intersection point if exist and None if not exist.

    """
    # Implementation:
    x1 = lineSegment1Start[0]
    y1 = lineSegment1Start[1]
    x2 = lineSegment1End[0]
    y2 = lineSegment1End[1]

    x3 = lineSegment2Start[0]
    y3 = lineSegment2Start[1]
    x4 = lineSegment2End[0]
    y4 = lineSegment2End[1]

    utDenominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if 0 == utDenominator:
        return None

    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / utDenominator
    u = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / utDenominator
    if 0 < t < 1 and 0 < u < 1:
        x = x1 + t * (x2 - x1)  # intersection point coordinates
        y = y1 + t * (y2 - y1)
        return [x, y]
    else:
        return None


def multiPolygonNdimSmoothMultiStepRectangleWindowCrop(
    windowX1=0,
    windowX2=100,
    windowY1=0,
    windowY2=100,
    multiPolygons=[[[[-10, -10], [-10, 10], [10, 10], [10, -10]]]],
    transitionOffsets=1,
    transitionSmoothnesses=1,
    transitionFunctions=lambda x: 1 if x >= 0 else 0,
):
    """
    This tries regularise the multipolygon steps related
    parameters and / or arguments of multiPolygonsNDimSmoothStaircaseFunction
    i. e. the multipolygon, the edge transition offsets, smoothnesses,
    functions, and then crops the polygons with a rectangular crop
    window. The edges of the polygons that lie on the edge of the window gets
    a heaviside step function transition.

    Parameters
    ----------
    windowX1 : float, optional
        Left vertical edge of the rectangular window.
        The default is 0.
    windowX2 : float, optional
        Right vertical edge of the rectangular window.
        The default is 100.
    windowY1 : float, optional
        Bottom horizontal edge of the rectangular window.
        The default is 0.
    windowY2 : float, optional
        Top horizontal edge of the rectangular window.
        The default is 100.
    multiPolygons : TYPE, optional
        DESCRIPTION.
        The default is [
            [
                [
                    [-10, -10],
                    [-10, 10],
                    [10, 10],
                    [10, -10]
                ]
            ]
        ].
    transitionOffsets : nested list-likes of floats, float, optional
        Transiton offsets associated for each edges, in a potentially
        irregular format.
        The default is 1.
    transitionSmoothnesses : nested list-likes of floats, float, optional
        Transiton smoothnesses associated for each edges, in a potentially
        irregular format.
        The default is 1.
    transitionFunctions : nested list-likes of functions, function, optional
        Transiton functions associated for each edges, in a potentially
        irregular format.
        The default is lambda x: 1 if x >= 0 else 0.

    Returns
    -------
    regularizedMultiPolygons : list of lists of lists of lists of two floats
        Cropped and regularised multipolygon
    regularizedTransitionOffsets : lists of lists of lists of floats
        Cropped and regularised multipolygon's transition offsets that
        are associated to each edge.
    regularizedTransitionSmoothnesses : lists of lists of lists of floats
        Cropped and regularised multipolygon's transition smoothnesses that
        are associated to each edge.
    regularizedTransitionFunctions : lists of lists of lists of functions
        Cropped and regularised multipolygon's transition functions that
        are associated to each edge.

    """
    # Regularizing the multipolygon steps
    regularizedMultiPolygons = multiPolygonsRegularization(multiPolygons)
    regularizedTransitionOffsets = multiPolygonsVertexEdgePropertyRegularization(
        regularizedMultiPolygons, transitionOffsets
    )
    regularizedTransitionSmoothnesses = multiPolygonsVertexEdgePropertyRegularization(
        regularizedMultiPolygons, transitionSmoothnesses
    )
    regularizedTransitionFunctions = multiPolygonsVertexEdgePropertyRegularization(
        regularizedMultiPolygons, transitionFunctions
    )

    # Adding multipolygon-window edge intersection points
    for multiPolygonIndex in range(len(regularizedMultiPolygons)):
        for polygonIndex in range(len(regularizedMultiPolygons[multiPolygonIndex])):
            vertexIndex = 0
            while vertexIndex < len(
                regularizedMultiPolygons[multiPolygonIndex][polygonIndex]
            ):
                polygonWithEndPoint = regularizedMultiPolygons[multiPolygonIndex][
                    polygonIndex
                ] + [regularizedMultiPolygons[multiPolygonIndex][polygonIndex][0]]
                edgeVertex1 = polygonWithEndPoint[vertexIndex]
                edgeVertex2 = polygonWithEndPoint[vertexIndex + 1]

                edgeX1intersection = twoOpenLineSegmentIntersection2D(
                    edgeVertex1, edgeVertex2, [windowX1, windowY1], [windowX1, windowY2]
                )
                edgeX2intersection = twoOpenLineSegmentIntersection2D(
                    edgeVertex1, edgeVertex2, [windowX2, windowY1], [windowX2, windowY2]
                )
                edgeY1intersection = twoOpenLineSegmentIntersection2D(
                    edgeVertex1, edgeVertex2, [windowX1, windowY1], [windowX2, windowY1]
                )
                edgeY2intersection = twoOpenLineSegmentIntersection2D(
                    edgeVertex1, edgeVertex2, [windowX1, windowY2], [windowX2, windowY2]
                )
                if edgeX1intersection is not None:
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex].insert(
                        vertexIndex + 1, edgeX1intersection
                    )
                    regularizedTransitionOffsets[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    regularizedTransitionSmoothnesses[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionSmoothnesses[multiPolygonIndex][
                            polygonIndex
                        ][vertexIndex],
                    )
                    regularizedTransitionFunctions[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    vertexIndex += 1
                elif edgeX2intersection is not None:
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex].insert(
                        vertexIndex + 1, edgeX2intersection
                    )
                    regularizedTransitionOffsets[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    regularizedTransitionSmoothnesses[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionSmoothnesses[multiPolygonIndex][
                            polygonIndex
                        ][vertexIndex],
                    )
                    regularizedTransitionFunctions[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    vertexIndex += 1
                elif edgeY1intersection is not None:
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex].insert(
                        vertexIndex + 1, edgeY1intersection
                    )
                    regularizedTransitionOffsets[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    regularizedTransitionSmoothnesses[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionSmoothnesses[multiPolygonIndex][
                            polygonIndex
                        ][vertexIndex],
                    )
                    regularizedTransitionFunctions[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    vertexIndex += 1
                elif edgeY2intersection is not None:
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex].insert(
                        vertexIndex + 1, edgeY2intersection
                    )
                    regularizedTransitionOffsets[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    regularizedTransitionSmoothnesses[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionSmoothnesses[multiPolygonIndex][
                            polygonIndex
                        ][vertexIndex],
                    )
                    regularizedTransitionFunctions[multiPolygonIndex][
                        polygonIndex
                    ].insert(
                        vertexIndex + 1,
                        regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                            vertexIndex
                        ],
                    )
                    vertexIndex += 1
                vertexIndex += 1

    # Translating points outside the window to the edges of the window and
    # Setting the edges on window edges to heaviside function transition
    for multiPolygonIndex in range(len(regularizedMultiPolygons)):
        for polygonIndex in range(len(regularizedMultiPolygons[multiPolygonIndex])):
            polygonWithEndPoint = regularizedMultiPolygons[multiPolygonIndex][
                polygonIndex
            ] + [regularizedMultiPolygons[multiPolygonIndex][polygonIndex][0]]
            for vertexIndex in range(
                len(regularizedMultiPolygons[multiPolygonIndex][polygonIndex])
            ):
                edgeVertex1 = polygonWithEndPoint[vertexIndex]
                edgeVertex2 = polygonWithEndPoint[vertexIndex + 1]
                if (
                    not (windowX1 < edgeVertex1[0] < windowX2)
                    or not (windowY1 < edgeVertex1[1] < windowY2)
                ) and (
                    not (windowX1 < edgeVertex2[0] < windowX2)
                    or not (windowY1 < edgeVertex2[1] < windowY2)
                ):
                    regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ] = 0
                    regularizedTransitionSmoothnesses[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ] = 0
                    regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ] = lambda x: 1 if x >= 0 else 0

                edgeVertex1[0] = min(max(edgeVertex1[0], windowX1), windowX2)
                edgeVertex1[1] = min(max(edgeVertex1[1], windowY1), windowY2)
                regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                    vertexIndex
                ] = edgeVertex1

    # Denoting redundant vertices in the regularized multipolygon list
    regularizedMultiPolygonsRedundantVerticesIndex = []
    for multiPolygonIndex in range(len(regularizedMultiPolygons)):
        for polygonIndex in range(len(regularizedMultiPolygons[multiPolygonIndex])):
            for vertexIndex in range(
                1, len(regularizedMultiPolygons[multiPolygonIndex][polygonIndex]) - 1
            ):
                if (
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex - 1
                    ][0]
                    == windowX1
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ][0]
                    == windowX1
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex + 1
                    ][0]
                    == windowX1
                ):
                    regularizedMultiPolygonsRedundantVerticesIndex.append(
                        (multiPolygonIndex, polygonIndex, vertexIndex)
                    )
                elif (
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex - 1
                    ][0]
                    == windowX2
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ][0]
                    == windowX2
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex + 1
                    ][0]
                    == windowX2
                ):
                    regularizedMultiPolygonsRedundantVerticesIndex.append(
                        (multiPolygonIndex, polygonIndex, vertexIndex)
                    )
                elif (
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex - 1
                    ][1]
                    == windowY1
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ][1]
                    == windowY1
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex + 1
                    ][1]
                    == windowY1
                ):
                    regularizedMultiPolygonsRedundantVerticesIndex.append(
                        (multiPolygonIndex, polygonIndex, vertexIndex)
                    )
                elif (
                    regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex - 1
                    ][1]
                    == windowY2
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex
                    ][1]
                    == windowY2
                    and regularizedMultiPolygons[multiPolygonIndex][polygonIndex][
                        vertexIndex + 1
                    ][1]
                    == windowY2
                ):
                    regularizedMultiPolygonsRedundantVerticesIndex.append(
                        (multiPolygonIndex, polygonIndex, vertexIndex)
                    )

    # Eliminating the redundant vertices
    regularizedMultiPolygons = [
        [
            [
                regularizedMultiPolygons[multiPolygonIndex][polygonIndex][vertexIndex]
                for vertexIndex in range(
                    len(regularizedMultiPolygons[multiPolygonIndex][polygonIndex])
                )
                if (
                    (multiPolygonIndex, polygonIndex, vertexIndex)
                    not in regularizedMultiPolygonsRedundantVerticesIndex
                )
            ]
            for polygonIndex in range(len(regularizedMultiPolygons[multiPolygonIndex]))
        ]
        for multiPolygonIndex in range(len(regularizedMultiPolygons))
    ]
    regularizedTransitionOffsets = [
        [
            [
                regularizedTransitionOffsets[multiPolygonIndex][polygonIndex][
                    vertexIndex
                ]
                for vertexIndex in range(
                    len(regularizedTransitionOffsets[multiPolygonIndex][polygonIndex])
                )
                if (
                    (multiPolygonIndex, polygonIndex, vertexIndex)
                    not in regularizedMultiPolygonsRedundantVerticesIndex
                )
            ]
            for polygonIndex in range(
                len(regularizedTransitionOffsets[multiPolygonIndex])
            )
        ]
        for multiPolygonIndex in range(len(regularizedTransitionOffsets))
    ]
    regularizedTransitionSmoothnesses = [
        [
            [
                regularizedTransitionSmoothnesses[multiPolygonIndex][polygonIndex][
                    vertexIndex
                ]
                for vertexIndex in range(
                    len(
                        regularizedTransitionSmoothnesses[multiPolygonIndex][
                            polygonIndex
                        ]
                    )
                )
                if (
                    (multiPolygonIndex, polygonIndex, vertexIndex)
                    not in regularizedMultiPolygonsRedundantVerticesIndex
                )
            ]
            for polygonIndex in range(
                len(regularizedTransitionSmoothnesses[multiPolygonIndex])
            )
        ]
        for multiPolygonIndex in range(len(regularizedTransitionSmoothnesses))
    ]
    regularizedTransitionFunctions = [
        [
            [
                regularizedTransitionFunctions[multiPolygonIndex][polygonIndex][
                    vertexIndex
                ]
                for vertexIndex in range(
                    len(regularizedTransitionFunctions[multiPolygonIndex][polygonIndex])
                )
                if (
                    (multiPolygonIndex, polygonIndex, vertexIndex)
                    not in regularizedMultiPolygonsRedundantVerticesIndex
                )
            ]
            for polygonIndex in range(
                len(regularizedTransitionFunctions[multiPolygonIndex])
            )
        ]
        for multiPolygonIndex in range(len(regularizedTransitionFunctions))
    ]

    return (
        regularizedMultiPolygons,
        regularizedTransitionOffsets,
        regularizedTransitionSmoothnesses,
        regularizedTransitionFunctions,
    )


# Periphery related functions


class Point(ctypes.Structure):  # This needed for the mouse position
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def getMousePointerPosition():
    """
    This function returns the position of the mouse pointer on the screen
    using the ctypes module.
    The origo is in the upper left corner of the first monitor

    Returns
    -------
    int
        Horizontal position of the mouse.
    int
        Vertical position of the mouse.

    """
    point = Point()
    ctypes.windll.user32.GetCursorPos(ctypes.pointer(point))
    return point.x, point.y


def setMousePointerPosition(x, y):
    """
    This function sets the position of the mouse pointer.

    Parameters
    ----------
    x : int
        Horizontal position of the mouse.
    y : int
        Vertical position of the mouse.

    Returns
    -------
    bool
        Whether the procedure succeded or not.

    """
    success = ctypes.windll.user32.SetCursorPos(
        ctypes.c_long(int(x)),
        ctypes.c_long(int(y)),
    )
    if success:
        return True
    else:
        return False


# Gaming related automatisations with classes, functions


class MultiStateStepper:
    """
    This class implements a multi states stepper. It accepts a list of
    states on which the user can step through, and request the states.
    It can be cyclic which means that if the user reaches the end then,
    steps to the other end.

    For games it is very useful to step between sequences of features, or
    even to control an axis with buttons.

    Attributes
    ----------
    stateList : list of any types
        The state list on which the user steps through.
    stateIndex: integer
        The list index of the current state.
    cycle: bool
        If the stepper will be cyclic. If true then the end of the
        list is reached then the stepper jumps to the other end. If False
        then user cannot step further.

    Methods
    -------
    getParameters()
        Returns a dict of the defining class instance attributes.
    getStateIndex()
        Returns the stateIndex attribute.
    setStateIndex(stateIndex=0)
        Sets the stateIndex attribute.
    getState()
        Returns the current state.
    step(stepLength=1)
        Steps through the state list.
    nextState(stepLength=1)
        Steps to the next state on the statelist and returns the state.
    """

    def __init__(self, stateList, initialStateIndex, cycle=False):
        """
        Constructor function of the class

        Parameters
        ----------
        stateList : list of any types
            The value given to this argument goes to the attribute with the
            corresponding name.
        initialStateIndex : integer
            The value given to this argument goes to the stateIndex attribute.
        cycle : TYPE, optional
            The value given to this argument goes to the attribute with the
            corresponding name.
            The default is False.

        Returns
        -------
        None.

        """
        self.__setParameters(stateList, initialStateIndex, cycle)

    def getParameters(self):
        """
        This function returns the defining attributes of the class instane in a
        dictionary format.

        Returns
        -------
        dict
            Parameters i. e. attributes of the class instance. It can be used
            to instanciate the same object.

        """
        return dict(
            stateList=self.__stateList, stateIndex=self.__stateIndex, cycle=self.__cycle
        )

    def __setParameters(self, stateList=None, stateIndex=None, cycle=None):
        """
        This function can set all the attributes of the class

        Parameters
        ----------
        stateList : list of any type, None, optional
            The value given to this argument goes to the attribute with the
            corresponding name.
            The default is None. If None, no change happens.
        stateIndex : integer, None, optional
            The value given to this argument goes to the attribute with the
            corresponding name.
            The default is None. If None, no change happens.
        cycle : bool, optional
            The value given to this argument goes to the attribute with the
            corresponding name.
            The default is None. If None, no change happens.

        Returns
        -------
        None.

        """
        self.__stateList = self.__stateList if stateList is None else stateList
        self.__stateIndex = (
            self.__stateIndex if stateIndex is None else stateIndex
        ) % len(self.__stateList)
        self.__cycle = self.__cycle if cycle is None else cycle

    parameters = property(
        fget=getParameters,
        doc="""
        Defining attributes of the class instance in a dictionary format.
        It can be used to instantiate the same instance by giving it
        to the constructor as keyword arguments.
        """,
    )

    def getStateIndex(self):
        """
        This function returns the stateIndex attribute.
        """
        return self.__stateIndex

    def setStateIndex(self, stateIndex=0):
        """
        This function sets the stateIndex attribute.

        Parameters
        ----------
        stateIndex : int, optional
            The value given to this argument goes to the attribute with the
            corresponding name.
            The default is 0.

        Returns
        -------
        None.

        """
        self.__setParameters(stateIndex=stateIndex)

    stateIndex = property(
        fget=getStateIndex,
        fset=setStateIndex,
        doc="""
        The index of the current state of the stepper.
        """,
    )

    def getState(self):
        """
        This function returns the current state denoted by the stateIndex
        attribute.

        Returns
        -------
        any type
            The current state value.

        """
        return self.__stateList[self.__stateIndex]

    state = property(
        fget=getState,
        doc="""
        Current state of that which the stateIndex point to.
        """,
    )

    def step(self, stepLength=1):
        """
        This function steps the stepper to the next state.
        It modifies stateIndex attribute from the index of the
        current state to the index of the next state, according to the step
        length. If the cyclic attribute is through
        then cycles through the states. If cyclic attribute is False then
        it will not step further then the
        end of the list in the given direction.

        Parameters
        ----------
        stepLength : int, optional
            The length of the step. Larger then 1 means that that N - 1
            states are jumped over altogether.
            If negative then it step backwards (lowers the stateIndex).
            The default is 1.

        Returns
        -------
        None.

        """
        if self.__cycle:
            self.__stateIndex = (self.__stateIndex + stepLength) % len(self.__stateList)
        else:
            self.__stateIndex = max(
                min(self.__stateIndex + stepLength, len(self.__stateList) - 1), 0
            )

    def nextState(self, stepLength=1):
        """
        Steps the stepper with the step function to the next state and
        then gets the state with the getState function.

        Parameters
        ----------
        stepLength : int, optional
            The same true as for the corresponding argument
            of the step function.
            The default is 1.

        Returns
        -------
        any type
            The current state value.

        """
        self.step(stepLength)
        return self.getState()


class MouseJoystick:
    """
    This class implements the mouse joystick concept, where two virtual
    joystick axes are controlled by the position of the mouse pointer
    on the screen. The implementation usese the getMousePointerPosition
    function.

    Attributes
    ----------
    centre : list-like of two floats
        Centre of point of the mouse joystick on the screen, where if the
        mouse pointer is put then the joystick axes values will be (0, 0).
    boundaryFromCentre : unsigned float
        This value determines the half-edge length of the mouse joystick
        boundary square on the screen whose middle point is the centre.
        On the respective boundary, the mouse joystick physical
        axis value reaches its absolute value maximum. Outside this
        square, the joystick physical axes obtains the square edge boundary
        value in the respective direction from the centre.
    outputAxisMax : unsigned int
        The absolute value maximum "physical" axis value of the mouse joystick.
    deadzoneRatio : unsigned float that is lesser then 1
        This determines the radius of the deadzone circular deadzone region.
        The radius of the region on the screen is given by deadzoneRatio *
        boundaryFromCentre. In the deadzone logical axes value will have
        (0, 0) value.
    nonLinearityExponent : float
        The exponent of the non-linearity applied on the deadzone applyied
        logical axes value.

    Methods
    -------
        getParameters()
            Returns the defining attributes of class instances in a
            dictionary format. It can be used to directly instantiate.
        getPhysicalAxesValues()
            Returns the physical values of the joystick axes.
        getLogicalAxesValues()
            Returns the logical axes values of the joystick axes values.
            The deadzone and non-linearity is applied.
        centreMouseJoystick()
            This function centres the mouse joystick by putting the mouse
            pointer in the centre.

    """

    def __init__(
        self,
        centre=(
            ctypes.windll.user32.GetSystemMetrics(0) / 2,
            ctypes.windll.user32.GetSystemMetrics(1) / 2,
        ),
        boundaryFromCentre=ctypes.windll.user32.GetSystemMetrics(1) / 2,
        outputAxisMax=16382,
        deadzoneRatio=0.05,
        nonLinearityExponent=1,
    ):
        """
        Constructor function for class instantiation.

        Parameters
        ----------
        centre : list-like of two floats, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is (
                ctypes.windll.user32.GetSystemMetrics(0) / 2,
                ctypes.windll.user32.GetSystemMetrics(1) / 2
            ).
        boundaryFromCentre : unsigned integer, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is ctypes.windll.user32.GetSystemMetrics(1) / 2.
        outputAxisMax : unsigned integer, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is 16382.
        deadzoneRatio : unsigned float lesser then 1, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is 0.05.
        nonLinearityExponent : float, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is 1.

        Returns
        -------
        None.

        """
        self.__centre = centre
        self.__boundaryFromCentre = boundaryFromCentre
        self.__outputAxisMax = outputAxisMax
        self.__deadzoneRatio = deadzoneRatio
        self.__nonLinearityExponent = nonLinearityExponent

    def getParameters(self):
        """
        This function returns the defining attributes of the classes instance
        in a dictionary. It can be used to instantiate.

        Returns
        -------
        dictionary
            Defining class instance attributes.

        """
        return dict(
            centre=self.__centre,
            boundaryFromCentre=self.__boundaryFromCentre,
            outputAxisMax=self.__outputAxisMax,
            deadzoneRatio=self.__deadzoneRatio,
            nonLinearityExponent=self.__nonLinearityExponent,
        )

    def __setParameters(
        self,
        centre=None,
        boundaryFromCentre=None,
        outputAxisMax=None,
        deadzoneRatio=None,
        nonLinearityExponent=None,
    ):
        """
        This function allows for setting the defining class attributes.

        Parameters
        ----------
        centre : list-like of two floats, None, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is None. If None, then no change happens.
        boundaryFromCentre : unsigned integer, None, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is None. If None, then no change happens.
        outputAxisMax : unsigned integer, None, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is None. If None, then no change happens.
        deadzoneRatio : unsigned float lesser then 1, None, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is None. If None, then no change happens.
        nonLinearityExponent : float, None, optional
            This goes to the class instance attribute with the correspoinding
            name.
            The default is None. If None, then no change happens.

        Returns
        -------
        None.

        """
        self.__centre = self.__centre if centre is None else centre
        self.__boundaryFromCentre = (
            self.__boundaryFromCentre
            if boundaryFromCentre is None
            else boundaryFromCentre
        ) % len(self.__stateList)
        self.__outputAxisMax = (
            self.__outputAxisMax if outputAxisMax is None else outputAxisMax
        )
        self.__deadzoneRatio = (
            self.__deadzoneRatio if deadzoneRatio is None else deadzoneRatio
        )
        self.__nonLinearityExponent = (
            self.__nonLinearityExponent
            if nonLinearityExponent is None
            else nonLinearityExponent
        )

    parameters = property(
        fget=getParameters,
        doc="""
        Defining attributes of the class instance in a dictionary format.
        It can be used to instantiate the same instance by giving it
        to the constructor as keyword arguments.
        """,
    )

    def getPhysicalAxesValues(self):
        """
        This function returns the physical joystick axes values generated
        by the mouse joystick.
        It uses the return of the getMousePointerPosition function.

        Returns
        -------
        axesValue : list of two floats
            The physical joystick axes values. Within the boundary square of
            the mouse joystick it is proportional to the relative position
            of the mouse pointer from the edge.

        """
        mousePointerPosition = getMousePointerPosition()
        mousePointerRelativePosition = (
            mousePointerPosition[0] - self.__centre[0],
            mousePointerPosition[1] - self.__centre[1],
        )
        axesValue = (
            min(
                max(
                    mousePointerRelativePosition[0]
                    / self.__boundaryFromCentre
                    * self.__outputAxisMax,
                    -self.__outputAxisMax,
                ),
                self.__outputAxisMax,
            ),
            -min(
                max(
                    mousePointerRelativePosition[1]
                    / self.__boundaryFromCentre
                    * self.__outputAxisMax,
                    -self.__outputAxisMax,
                ),
                self.__outputAxisMax,
            ),
        )
        return axesValue

    physicalAxesValues = property(
        fget=getPhysicalAxesValues,
        doc="""
        The physical joystick axes values. Within the boundary square of
        the mouse joystick it is proportional to the relative position
        of the mouse pointer from the edge.
        """,
    )

    def getLogicalAxesValues(self):
        """
        This function returns the logical joystick axes values generated
        by the mouse joystick.

        Returns
        -------
        list of two floats
            The logical axes values of the joystick. This is generated by
            applying the deadzone and non-linearity transformation upon
            the physical joystick axes values.

        """
        physicalAxesValues = self.getPhysicalAxesValues()

        # Applying deadzone
        physicalAxesValuesMagnitude = math.sqrt(
            physicalAxesValues[0] ** 2 + physicalAxesValues[1] ** 2
        )
        if 0 == physicalAxesValuesMagnitude:
            return (0, 0)
        physicalAxesValuesNormed = (
            physicalAxesValues[0] / physicalAxesValuesMagnitude,
            physicalAxesValues[1] / physicalAxesValuesMagnitude,
        )
        boundarySquareDistanceFromCentre = self.__outputAxisMax * min(
            1 / abs(physicalAxesValuesNormed[0])  # 1 / abs(cos(theta))
            if physicalAxesValuesNormed[0] != 0
            else float("inf"),
            1 / abs(physicalAxesValuesNormed[1])  # 1 / abs(sin(theta))
            if physicalAxesValuesNormed[1] != 0
            else float("inf"),
        )  # distance centred boundary square points from the centre
        deadzonedAxesValueMagnitude = (
            clippedReLU(
                (
                    physicalAxesValuesMagnitude
                    - self.__deadzoneRatio * self.__outputAxisMax
                )
            )
            * boundarySquareDistanceFromCentre
            / (
                boundarySquareDistanceFromCentre
                - self.__deadzoneRatio * self.__outputAxisMax
            )
        )
        deadzonedAxesValues = (
            physicalAxesValuesNormed[0] * deadzonedAxesValueMagnitude,
            physicalAxesValuesNormed[1] * deadzonedAxesValueMagnitude,
        )

        # Applying non-linearity
        nonLinearisedAxesValues = (
            math.copysign(
                (deadzonedAxesValues[0] / self.__outputAxisMax)
                ** self.__nonLinearityExponent
                * self.__outputAxisMax,
                deadzonedAxesValues[0],
            ),
            math.copysign(
                (deadzonedAxesValues[1] / self.__outputAxisMax)
                ** self.__nonLinearityExponent
                * self.__outputAxisMax,
                deadzonedAxesValues[1],
            ),
        )
        return nonLinearisedAxesValues

    logicalAxesValues = property(
        fget=getLogicalAxesValues,
        doc="""
        The logical axes values of the joystick. This is generated by
        applying the deadzone and non-linearity transformation upon
        the physical joystick axes values.
        """,
    )

    def centreMouseJoystick(self):
        """
        This function centres the mouse joystick by putting the mouse pointer
        on the screen coordinates contained in the centre attribute.
        It does this via the setMousePointerPosition function.

        Returns
        -------
        bool
            Whether the centring succeeded or not.

        """
        return setMousePointerPosition(*self.__centre)


class AxesCombiner:
    """
    This class implements  a combined axis from two separate axis.
    The combined axis value is proprtional to the normed difference of the
    two separate axes.

    For games, it is suitable to combine to racing pedal into a rudder pedal.

    Inspiration for the implementation:
        https://gist.github.com/gyrovague/a2a4ef1bc5f84936ebcfb7f72ca67b08

    Attributes
    ----------
    leftAxisMax : unsigned integer
        The absolute value maximum that the left axis value can take.
    rightAxisMax : unsigned integer
        The absolute value maximum that the right axis value can take.
    outputAxisMax : unsigned integer
        The absolute value maximum that the combined axis value can take.

    Methods
    -------
    getParameters()
        Returns the defining attributes of class instances in a
        dictionary format. It can be used to directly instantiate.

    """

    def __init__(self, leftAxisMax, rightAxisMax, outputAxisMax):
        self.__leftAxisMax = leftAxisMax
        self.__rightAxisMax = rightAxisMax
        self.__outputAxisMax = outputAxisMax

    def getParameters(self):
        """
        This function returns the defining attributes of the classes instance
        in a dictionary. It can be used to instantiate.

        Returns
        -------
        dictionary
            Defining class instance attributes.

        """
        return dict(
            stateList=self.__leftAxisMax,
            stateIndex=self.__rightAxisMax,
            outputAxisMax=self.__outputAxisMax,
        )

    def __setParameters(self, leftAxisMax=None, rightAxisMax=None, outputAxisMax=None):
        """
        This function allows for setting the defining class attributes.

        Parameters
        ----------
        leftAxisMax : unsigned integer, None, optional
            This goes to the class instance attribute with the corresponding
            name. If None, then no change happens.
            The default is None.
        rightAxisMax : unsigned integer, None, optional
            This goes to the class instance attribute with the corresponding
            name. If None, then no change happens.
            The default is None.
        outputAxisMax : unsigned integer, None, optional
            This goes to the class instance attribute with the corresponding
            name. If None, then no change happens.
            The default is None.

        Returns
        -------
        None.

        """
        self.__leftAxisMax = self.__leftAxisMax if leftAxisMax is None else leftAxisMax
        self.__rightAxisMax = (
            self.__rightAxisMax if rightAxisMax is None else rightAxisMax
        )
        self.__outputAxisMax = (
            self.__outputAxisMax if outputAxisMax is None else outputAxisMax
        )

    parameters = property(
        fget=getParameters,
        doc="""
        Defining attributes of the class instance in a dictionary format.
        It can be used to instantiate the same instance by giving it
        to the constructor as keyword arguments.
        """,
    )

    def axisValue(self, leftAxisValue, rightAxisValue):
        """
        This function returns the axis value of the combined axis.

        Parameters
        ----------
        leftAxisValue : float or integer
            The current value of the left axis.
        rightAxisValue : TYPE
            The current value of the right axis.

        Returns
        -------
        outputAxisValue : float or integer
            The value of the combined axis.

        """
        outputAxisValue = (
            (
                (self.__rightAxisMax - float(rightAxisValue)) / self.__rightAxisMax
                - (self.__leftAxisMax - float(leftAxisValue)) / self.__leftAxisMax
            )
            * self.__outputAxisMax
            / 2
        )
        return outputAxisValue


class AutomaticSimpleCockpitHeadPositioner:
    """
    This class implements the a simple automatic head positioner for vehicle
    cockipt view to enhance situational awareness. The implementation
    utilises an $\\mathbb{R}^2 \\to \\mathbb{R}^3$ staircase function that
    parcels the view domain  i. e. view region the following way for the
    left and right hemisphere:
    Vertical division:
        Upward view, Midward view,  Downward view.
    Horizontal division:
        Forward view, Forward-sideward view, Sideward view, Backward view.
    Note that the the division is symmetric, because a symmetric cockpit is
    assumed.
    The generally ideal head positions are predefined for the regions.
    The user must give starting thresholds of these view regions,
    to translate out the view obstruction elements of the cockpit.

    Attributes
    ----------
    forwardSidewardViewStart : float
        Forward-sideward view parcel starting threshold. The treshold line
        is vertical.
    sidewardViewStart : float
        Sideward view parcel starting threshold. The treshold line
        is vertical.
    backwardViewStart : float
        Backward view parcel starting threshold. The treshold line
        is vertical.

    forwardDownwardViewStart : float
        In the forward region the starting threshold of the downward region.
        The threshold line is horizontal.
    forwardUpwardViewStart : float
        In the forward region the starting threshold of the upward region.
        The threshold line is horizontal.

    forwardSidewardUpwardViewStart : float
        In the forward-sideward region the starting threshold
        of the upward region.
        The threshold line is horizontal.
    forwardSidewardDownwardViewStart : float
        In the forward-sideward region the starting threshold
        of the downward region.
        The threshold line is horizontal.

    sidewardUpwardViewStart : float
        In the sideward region the starting threshold
        of the upward region.
        The threshold line is horizontal.
    sidewardDownwardViewStart : float
        In the sideward region the starting threshold
        of the downward region.
        The threshold line is horizontal.

    backwardUpwardViewStart : float
        In the backward region the starting threshold
        of the upward region.
        The threshold line is horizontal.
    backwardDownwardViewStart : float
        In the backward region the starting threshold
        of the downward region.
        The threshold line is horizontal.

    outputAxisMax : unsiged integer
        The absolute value maximum of the virtual joystick axes
        for which the head positions coordinates are given.

    Methods
    -------
    getParameters()
        Returns the defining attributes of class instances in a
        dictionary format. It can be used to directly instantiate.
    headPosition(horizontalHeadRotation=0, verticalHeadRotation=0)
        This function returns the head coordinates that is generated
        by the head positioner based on the current view orientation.
    plot(inputAxisMax=None, resolution=100)
        This function creates a heatmap figure for the three head position
        coordinate axis values based on the view orientation.
    """

    def __init__(
        self,
        forwardSidewardViewStart,
        sidewardViewStart,
        backwardViewStart,
        forwardUpwardViewStart,
        forwardDownwardViewStart,
        forwardSidewardUpwardViewStart,
        forwardSidewardDownwardViewStart,
        sidewardUpwardViewStart,
        sidewardDownwardViewStart,
        backwardUpwardViewStart,
        backwardDownwardViewStart,
        outputAxisMax,
    ):
        """
        The constructor of the class instance.

        Parameters
        ----------
        The values given to the parameters goes into the class instance
        attributes with the corresponding name.

        Returns
        -------
        None.
        """
        self.__setParameters(
            forwardSidewardViewStart,
            sidewardViewStart,
            backwardViewStart,
            forwardDownwardViewStart,
            forwardUpwardViewStart,
            forwardSidewardDownwardViewStart,
            forwardSidewardUpwardViewStart,
            sidewardDownwardViewStart,
            sidewardUpwardViewStart,
            backwardDownwardViewStart,
            backwardUpwardViewStart,
            outputAxisMax,
        )

    def getParameters(self):
        """
        This function returns the defining attributes of the classes instance
        in a dictionary. It can be used to instantiate.

        Returns
        -------
        dictionary
            Defining class instance attributes.

        """
        return dict(
            forwardSidewardViewStart=(self.__forwardSidewardViewStart),
            sidewardViewStart=(self.__sidewardViewStart),
            backwardViewStart=(self.__backwardViewStart),
            forwardDownwardViewStart=(self.__forwardDownwardViewStart),
            forwardUpwardViewStart=(self.__forwardUpwardViewStart),
            forwardSidewardDownwardViewStart=(self.__forwardSidewardDownwardViewStart),
            forwardSidewardUpwardViewStart=(self.__forwardSidewardUpwardViewStart),
            sidewardDownwardViewStart=(self.__sidewardDownwardViewStart),
            sidewardUpwardViewStart=(self.__sidewardUpwardViewStart),
            backwardDownwardViewStart=(self.__backwardDownwardViewStart),
            backwardUpwardViewStart=(self.__backwardUpwardViewStart),
            outputAxisMax=(self.__outputAxisMax),
        )

    def __setParameters(
        self,
        forwardSidewardViewStart=None,
        sidewardViewStart=None,
        backwardViewStart=None,
        forwardDownwardViewStart=None,
        forwardUpwardViewStart=None,
        forwardSidewardDownwardViewStart=None,
        forwardSidewardUpwardViewStart=None,
        sidewardDownwardViewStart=None,
        sidewardUpwardViewStart=None,
        backwardDownwardViewStart=None,
        backwardUpwardViewStart=None,
        outputAxisMax=None,
    ):
        """
        This function allows for setting the defining class attributes.

        Parameters
        ----------
        The values given to the parameters goes into the class instance
        attributes with the corresponding name. If None is given to a parameter
        then no change happens.
        The defaults are None-s.

        Returns
        -------
        None.
        """
        self.__forwardSidewardViewStart = (
            self.__forwardSidewardViewStart
            if forwardSidewardViewStart is None
            else forwardSidewardViewStart
        )
        self.__sidewardViewStart = (
            self.__sidewardViewStart if sidewardViewStart is None else sidewardViewStart
        )
        self.__backwardViewStart = (
            self.backwardViewStart if backwardViewStart is None else backwardViewStart
        )

        self.__forwardDownwardViewStart = (
            self.forwardDownwardViewStart
            if forwardDownwardViewStart is None
            else forwardDownwardViewStart
        )
        self.__forwardUpwardViewStart = (
            self.__forwardUpwardViewStart
            if forwardUpwardViewStart is None
            else forwardUpwardViewStart
        )

        self.__forwardSidewardDownwardViewStart = (
            self.forwardSidewardDownwardViewStart
            if forwardSidewardDownwardViewStart is None
            else forwardSidewardDownwardViewStart
        )
        self.__forwardSidewardUpwardViewStart = (
            self.__forwardSidewardUpwardViewStart
            if forwardSidewardUpwardViewStart is None
            else forwardSidewardUpwardViewStart
        )

        self.__sidewardDownwardViewStart = (
            self.sidewardDownwardViewStart
            if sidewardDownwardViewStart is None
            else sidewardDownwardViewStart
        )
        self.__sidewardUpwardViewStart = (
            self.sidewardUpwardViewStart
            if sidewardUpwardViewStart is None
            else sidewardUpwardViewStart
        )

        self.__backwardDownwardViewStart = (
            self.backwardDownwardViewStart
            if backwardDownwardViewStart is None
            else backwardDownwardViewStart
        )
        self.__backwardUpwardViewStart = (
            self.backwardUpwardViewStart
            if backwardUpwardViewStart is None
            else backwardUpwardViewStart
        )

        self.__outputAxisMax = (
            self.__outputAxisMax if outputAxisMax is None else outputAxisMax
        )

    parameters = property(
        fget=getParameters,
        doc="""
        Defining attributes of the class instance in a dictionary format.
        It can be used to instantiate the same instance by giving it
        to the constructor as keyword arguments.
        """,
    )

    def headPosition(self, horizontalHeadRotation=0, verticalHeadRotation=0):
        """
        This function returns the generally ideal head position based on the
        view orientation. It utilises a predefined staircase function.

        Parameters
        ----------
        horizontalHeadRotation : TYPE, optional
            The controller axis value of the axis which controls the horizontal
            plane head rotation (yaw). The rotation axis is vertical.
            The default is 0.
        verticalHeadRotation : TYPE, optional
            The controller axis value of the axis which controls the vertical
            plane head rotation (pitch). The rotation axis is horizontal.
            The default is 0.

        Returns
        -------
        list of three floats
            The the generally ideal head position based on the
            view orientation.

        """
        if (
            abs(horizontalHeadRotation) < self.__forwardSidewardViewStart
        ):  # Forward look
            if (
                verticalHeadRotation < self.__forwardDownwardViewStart
            ):  # Forward and downward look
                return (
                    0,  # horizontal position
                    self.__outputAxisMax,  # vertical positoin
                    self.__outputAxisMax,  # frontal position
                )
            elif (
                self.__forwardDownwardViewStart
                <= verticalHeadRotation
                < self.__forwardUpwardViewStart
            ):  # Forward and horizontal look
                return (
                    0,  # horizontal position
                    0,  # vertical positoin
                    0,  # frontal position
                )
            else:  # Forward and upward look
                return (
                    0,  # horizontal position
                    -self.__outputAxisMax,  # vertical positoin
                    self.__outputAxisMax,  # frontal position
                )
        elif (
            self.__forwardSidewardViewStart
            <= abs(horizontalHeadRotation)
            < self.__sidewardViewStart
        ):  # Forward-sideward look
            if (
                verticalHeadRotation < self.__forwardSidewardDownwardViewStart
            ):  # Forward-sideward and downward look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    self.__outputAxisMax,  # vertical positoin
                    self.__outputAxisMax,  # frontal position
                )
            elif (
                self.__forwardSidewardDownwardViewStart
                <= verticalHeadRotation
                < self.__forwardSidewardUpwardViewStart
            ):  # Forward-sideward and horizontal look
                return (
                    0,  # horizontal position
                    0,  # vertical positoin
                    0,  # frontal position
                )
            else:  # Forward-sideward and upward  look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    -self.__outputAxisMax,  # vertical positoin
                    self.__outputAxisMax,  # frontal position
                )
        elif (
            self.__sidewardViewStart
            <= abs(horizontalHeadRotation)
            < self.__backwardViewStart
        ):  # Sideward look
            if (
                verticalHeadRotation < self.__sidewardDownwardViewStart
            ):  # Sideward and downward look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    self.__outputAxisMax,  # vertical positoin
                    0,  # frontal position
                )
            elif (
                self.__sidewardDownwardViewStart
                <= verticalHeadRotation
                < self.__sidewardUpwardViewStart
            ):  # Sideward and horizontal look
                return (
                    0,  # horizontal position
                    0,  # vertical positoin
                    0,  # frontal position
                )
            else:  # Sideward and upward look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    -self.__outputAxisMax,  # vertical positoin
                    0,  # frontal position
                )

        else:  # Backward look
            if (
                verticalHeadRotation < self.__backwardDownwardViewStart
            ):  # Backward and downward look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    self.__outputAxisMax,  # vertical positoin
                    0,  # frontal position
                )
            elif (
                self.__backwardDownwardViewStart
                <= verticalHeadRotation
                < self.__backwardUpwardViewStart
            ):  # Backward and horizontal look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    0,  # vertical positoin
                    0,  # frontal position
                )
            else:  # Backward and upward  look
                return (
                    math.copysign(
                        self.__outputAxisMax, horizontalHeadRotation
                    ),  # horizontal position
                    -self.__outputAxisMax,  # vertical positoin
                    0,  # frontal position
                )

    def plot(self, inputAxisMax=None, resolution=100):
        """
        This function creates a heatmap figure for the three head position
        coordinate axis values based on the view orientation. The figure
        contains 3 heatmap plots under each other. For each plot,
        the horizontal axis corresponds to the controller axis that
        rotates the head in the horizontal plane (yaw),
        the vertical axis corresponds to controller axis that
        rotates the head in the  vertical plane (pitch),
        the heatmap values corresponds to the head positon coordinate generated
        by the head positioner.
        The sampling of the heatmap is uniform.

        Note that the function uses matplotlib and numpy to generate the
        figure. If these packages are not available then do not creates the
        figure.

        Parameters
        ----------
        inputAxisMax : integer, None, optional
            The absolute value maximum of the controller axes that control
            the view orientation.
            The default is None.
        resolution : Unsigned integer, optional
            The resolution of the uniform sampling of the heatmap.
            The default is 100.

        Returns
        -------
        None.

        """
        if (
            importlib.util.find_spec("numpy") is not None
            and importlib.util.find_spec("matplotlib") is not None
        ):
            if inputAxisMax is None:
                axisMax = self.__outputAxisMax
            else:
                axisMax = inputAxisMax

            import numpy as np
            import matplotlib
            import matplotlib.pyplot as plt

            # The horizontal and vertical rotation axis are the same
            axisDomain = np.linspace(-axisMax, axisMax, resolution)

            # manual meshgrid
            headPositions = [
                [self.headPosition(x, y) for x in axisDomain] for y in axisDomain
            ]
            horizontalHeadPositions = np.array(
                [[i[0] for i in j] for j in headPositions]
            )
            verticalHeadPositions = np.array([[i[1] for i in j] for j in headPositions])
            frontalHeadPositions = np.array([[i[2] for i in j] for j in headPositions])

            figure, axes = plt.subplots(nrows=3, figsize=(10, 30))
            colorMap = "viridis"

            axes[0].contourf(
                axisDomain,
                axisDomain,
                horizontalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[0].set_title("Horizontal head position")
            axes[0].set_xlabel("Horizontal head rotation axis value")
            axes[0].set_ylabel("Vertical head rotation axis value")

            axes[1].contourf(
                axisDomain,
                axisDomain,
                verticalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[1].set_title("Vertical head position")
            axes[1].set_xlabel("Horizontal head rotation axis value")
            axes[1].set_ylabel("Vertical head rotation axis value")

            axes[2].contourf(
                axisDomain,
                axisDomain,
                frontalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[2].set_title("Frontal head position")
            axes[2].set_xlabel("Horizontal head rotation axis value")
            axes[2].set_ylabel("Vertical head rotation axis value")

            colorbarAxis = figure.add_axes([0.95, 0.125, 0.05, 0.75])
            figure.colorbar(
                mappable=matplotlib.cm.ScalarMappable(
                    norm=matplotlib.colors.Normalize(
                        vmin=-axisMax, vmax=axisMax, clip=False
                    ),
                    cmap=colorMap,
                ),
                cax=colorbarAxis,
                ax=axes,
            )
            colorbarAxis.set_ylabel("Head position axis value")
        else:
            print(
                "Unable to plot, because matplotlib and numpy are not " + "available!"
            )


class AutomaticAdvancedCockpitHeadPositioner:
    """
    This class implements the an advanced automatic head positioner for vehicle
    cockipt view to enhance situational awareness. The implementation
    utilises an $\\mathbb{R}^2 \\to \\mathbb{R}^3$ multipolygon
    staircase function that user have to define such that the positioner
    translate out the view obstruction elements of the cockpit.
    The implementation utilises the multiPolygonsNDimSmoothStaircaseFunction
    function and the related functions.

    Note that the more vertices the multipolygons have the longer the
    calculation.

    Attributes
    ----------
    multiPolygonsDomain : same as for the multiPolygons argument for the
                          multiPolygonsNDimSmoothStaircaseFunction
        This goes to the multiPolygons argument of the
        multiPolygonsNDimSmoothStaircaseFunction function.
    headPositionVectorsRange : same as for the  stepVectors argument for the
                               multiPolygonsNDimSmoothStaircaseFunction
        This goes to the stepVectors argument of the
        multiPolygonsNDimSmoothStaircaseFunction function.
    inputAxisMax : unsiged integer
        The absolute value maximum of the controller axes
        that controls the view orientations.
    transitionOffsets : same as for the  same argument for the
                        multiPolygonsNDimSmoothStaircaseFunction
        This goes to the same argument of the
        multiPolygonsNDimSmoothStaircaseFunction function.
    transitionSmoothnesses : same as for the  same argument for the
                        multiPolygonsNDimSmoothStaircaseFunction
        This goes to the same argument of the
        multiPolygonsNDimSmoothStaircaseFunction function.
    transitionFunctions : same as for the  same argument for the
                        multiPolygonsNDimSmoothStaircaseFunction
        This goes to the same argument of the
        multiPolygonsNDimSmoothStaircaseFunction function.
    symmetricCockpit : bool
        Whether the cockpit is symmetric or not. If True then the cockpit is
        assumed to be symmetric. If true then only the right hemisphere should
        i. e. the region on which the axis value of the controller axis that
        controls horizontal plane head rotation (yaw) is positive or larger
        then the centre value.

    Methods
    -------
    getParameters()
        Returns the defining attributes of class instances in a
        dictionary format. It can be used to directly instantiate.
    headPosition(horizontalHeadRotation=0, verticalHeadRotation=0)
        This function returns the head coordinates that is generated
        by the head positioner based on the current view orientation.
    plot(inputAxisMax=None, resolution=100)
        This function creates a heatmap figure for the three head position
        coordinate axis values based on the view orientation.
    """

    def __init__(
        self,
        multiPolygonsDomain,
        headPositionVectorsRange,
        inputAxisMax,
        transitionOffsets=0,
        transitionSmoothnesses=0,
        transitionFunctions=lambda x: 1 if x >= 0 else 0,
        symmetricCockpit=True,
    ):
        """
        The constructor of the class instance.

        Parameters
        ----------
        The values given to the parameters goes into the class instance
        attributes with the corresponding name.

        Returns
        -------
        None.
        """
        self.__setParameters(
            multiPolygonsDomain,
            headPositionVectorsRange,
            inputAxisMax,
            transitionOffsets,
            transitionSmoothnesses,
            transitionFunctions,
            symmetricCockpit,
        )

    def getParameters(self, inputParameters=True):
        """
        This function returns the defining attributes of the classes instance
        in a dictionary. It can be used to instantiate.

        Parameters
        ----------
        inputParameters : bool
            Whether to return the user given instance attributes or to return
            the rectangle window cropped, regularised version of them, which
            the class instance uses for the head position calculation.
            If True, then returns the user given attributes.

        Returns
        -------
        dictionary
            Defining class instance attributes.

        """
        if inputParameters:
            return dict(
                multiPolygonsDomain=self.__multiPolygonsDomain,
                headPositionVectorsRange=self.__headPositionVectorsRange,
                inputAxisMax=self.__inputAxisMax,
                transitionOffsets=self.__transitionOffsets,
                transitionSmoothnesses=self.__transitionSmoothnesses,
                transitionFunctions=self.__transitionFunctions,
                symmetricCockpit=self.__symmetricCockpit,
            )
        else:
            return dict(
                multiPolygonsDomain=self.__croppedMultiPolygonsDomain,
                headPositionVectorsRange=self.__headPositionVectorsRange,
                inputAxisMax=self.__inputAxisMax,
                transitionOffsets=self.__croppedTransitionOffsets,
                transitionSmoothnesses=self.__croppedTransitionSmoothnesses,
                transitionFunctions=self.__croppedTransitionFunctions,
                symmetricCockpit=self.__symmetricCockpit,
            )

    def __setParameters(
        self,
        multiPolygonsDomain=None,
        headPositionVectorsRange=None,
        inputAxisMax=None,
        transitionOffsets=None,
        transitionSmoothnesses=None,
        transitionFunctions=None,
        symmetricCockpit=None,
    ):
        """
        This function allows for setting the defining class attributes.
        Internally it records the user given attributes, and a regularised and
        rectangle window cropped of them which is used for the actual
        calculation.

        Parameters
        ----------
        The values given to the parameters goes into the class instance
        attributes with the corresponding name. If None is given to a parameter
        then no change happens.
        The defaults are None-s.

        Returns
        -------
        None.
        """
        self.__multiPolygonsDomain = (
            multiPolygonsDomain
            if multiPolygonsDomain is not None
            else self.__multiPolygonsDomain
        )
        self.__headPositionVectorsRange = (
            headPositionVectorsRange
            if headPositionVectorsRange is not None
            else self.__headPositionVectorsRange
        )
        self.__inputAxisMax = (
            inputAxisMax if inputAxisMax is not None else self.__inputAxisMax
        )
        self.__symmetricCockpit = (
            symmetricCockpit
            if symmetricCockpit is not None
            else self.__symmetricCockpit
        )
        self.__transitionOffsets = (
            transitionOffsets
            if transitionOffsets is not None
            else self.__transitionOffsets
        )
        self.__transitionSmoothnesses = (
            transitionSmoothnesses
            if transitionSmoothnesses is not None
            else self.__transitionSmoothnesses
        )
        self.__transitionFunctions = (
            transitionFunctions
            if transitionFunctions is not None
            else self.__transitionFunctions
        )

        (
            self.__croppedMultiPolygonsDomain,
            self.__croppedTransitionOffsets,
            self.__croppedTransitionSmoothnesses,
            self.__croppedTransitionFunctions,
        ) = multiPolygonNdimSmoothMultiStepRectangleWindowCrop(
            windowX1=0 if self.__symmetricCockpit else -self.__inputAxisMax,
            windowX2=self.__inputAxisMax,
            windowY1=-self.__inputAxisMax,
            windowY2=self.__inputAxisMax,
            multiPolygons=(
                multiPolygonsDomain
                if multiPolygonsDomain is not None
                else self.__multiPolygonsDomain
            ),
            transitionOffsets=(
                transitionOffsets
                if transitionOffsets is not None
                else self.__transitionOffsets
            ),
            transitionSmoothnesses=(
                transitionSmoothnesses
                if transitionSmoothnesses is not None
                else self.__transitionSmoothnesses
            ),
            transitionFunctions=(
                transitionFunctions
                if transitionFunctions is not None
                else self.__transitionFunctions
            ),
        )

    parameters = property(
        fget=getParameters,
        doc="""
        Defining attributes of the class instance in a dictionary format.
        It can be used to instantiate the same instance by giving it
        to the constructor as keyword arguments.
        """,
    )

    def headPosition(self, horizontalHeadRotation=0, verticalHeadRotation=0):
        """
        This function returns the user defined ideal head position based on the
        view orientation. It utilises a userdefined staircase function.

        Parameters
        ----------
        horizontalHeadRotation : TYPE, optional
            The controller axis value of the axis which controls the horizontal
            plane head rotation (yaw). The rotation axis is vertical.
            The default is 0.
        verticalHeadRotation : TYPE, optional
            The controller axis value of the axis which controls the vertical
            plane head rotation (pitch). The rotation axis is horizontal.
            The default is 0.

        Returns
        -------
        list of three floats
            The the user defined ideal head position based on the
            view orientation.

        """
        if self.__symmetricCockpit and horizontalHeadRotation < 0:
            headPosition = multiPolygonsNDimSmoothStaircaseFunction(
                x=-horizontalHeadRotation,
                y=verticalHeadRotation,
                multiPolygons=self.__croppedMultiPolygonsDomain,
                stepVectors=self.__headPositionVectorsRange,
                transitionOffsets=self.__croppedTransitionOffsets,
                transitionSmoothnesses=self.__croppedTransitionSmoothnesses,
                transitionFunctions=self.__croppedTransitionFunctions,
            )
            headPosition[0] *= -1
        else:
            headPosition = multiPolygonsNDimSmoothStaircaseFunction(
                x=horizontalHeadRotation,
                y=verticalHeadRotation,
                multiPolygons=self.__croppedMultiPolygonsDomain,
                stepVectors=self.__headPositionVectorsRange,
                transitionOffsets=self.__croppedTransitionOffsets,
                transitionSmoothnesses=self.__croppedTransitionSmoothnesses,
                transitionFunctions=self.__croppedTransitionFunctions,
            )
        return headPosition

    def plot(self, resolution=100):
        """
        This function creates a heatmap figure for the three head position
        coordinate axis values based on the view orientation. The figure
        contains 3 heatmap plots under each other. For each plot,
        the horizontal axis corresponds to the controller axis that
        rotates the head in the horizontal plane (yaw),
        the vertical axis corresponds to controller axis that
        rotates the head in the  vertical plane (pitch),
        the heatmap values corresponds to the head positon coordinate generated
        by the head positioner.
        The sampling of the heatmap is uniform.

        Note that the function uses matplotlib and numpy to generate the
        figure. If these packages are not available then do not creates the
        figure.

        Parameters
        ----------
        resolution : Unsigned integer, optional
            The resolution of the uniform sampling of the heatmap.
            The default is 100.

        Returns
        -------
        None.

        """
        if (
            importlib.util.find_spec("numpy") is not None
            and importlib.util.find_spec("matplotlib") is not None
        ):
            axisMax = self.__inputAxisMax

            import numpy as np
            import matplotlib
            import matplotlib.pyplot as plt

            # The horizontal and vertical rotation axis are the same
            axisDomain = np.linspace(-axisMax, axisMax, resolution)

            # manual meshgrid
            headPositions = [
                [self.headPosition(x, y) for x in axisDomain] for y in axisDomain
            ]
            horizontalHeadPositions = np.array(
                [[i[0] for i in j] for j in headPositions]
            )
            verticalHeadPositions = np.array([[i[1] for i in j] for j in headPositions])
            frontalHeadPositions = np.array([[i[2] for i in j] for j in headPositions])

            figure, axes = plt.subplots(nrows=3, figsize=(10, 30))
            colorMap = "viridis"

            axes[0].contourf(
                axisDomain,
                axisDomain,
                horizontalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[0].set_title("Horizontal head position")
            axes[0].set_xlabel("Horizontal head rotation axis value")
            axes[0].set_ylabel("Vertical head rotation axis value")

            axes[1].contourf(
                axisDomain,
                axisDomain,
                verticalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[1].set_title("Vertical head position")
            axes[1].set_xlabel("Horizontal head rotation axis value")
            axes[1].set_ylabel("Vertical head rotation axis value")

            axes[2].contourf(
                axisDomain,
                axisDomain,
                frontalHeadPositions,
                cmap=colorMap,
                levels=axisDomain,
            )
            axes[2].set_title("Frontal head position")
            axes[2].set_xlabel("Horizontal head rotation axis value")
            axes[2].set_ylabel("Vertical head rotation axis value")

            colorbarAxis = figure.add_axes([0.95, 0.125, 0.05, 0.75])
            figure.colorbar(
                mappable=matplotlib.cm.ScalarMappable(
                    norm=matplotlib.colors.Normalize(
                        vmin=-axisMax, vmax=axisMax, clip=False
                    ),
                    cmap=colorMap,
                ),
                cax=colorbarAxis,
                ax=axes,
            )
            colorbarAxis.set_ylabel("Head position axis value")
        else:
            print(
                "Unable to plot, because matplotlib and numpy are not " + "available!"
            )
