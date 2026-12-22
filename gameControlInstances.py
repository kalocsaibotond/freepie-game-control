# -*- coding: utf-8 -*-
"""
This is an auxiliary module for the gameControl module. It contains notable
instances of the gameControl defined classes in dictionaries for each class.
The reason why these notable sources are outsourced in this file is to ease
the adding of new user defined instances in this file (and to prevent
unwanted modifications in the gameControl module).
The instances are created for VJoy control emulator.

@author: Botond Kalocsai
"""

import gameControl as gc

__version__ = "1.0.0"

VJoyAxisMax = 16382


MSSInstancesVJoy = {
    "freeLooking": gc.MultiStateStepper(
        stateList=[False, True], initialStateIndex=0, cycle=True
    ),
    "minMidStateZoom": gc.MultiStateStepper(
        stateList=[-VJoyAxisMax, 0], initialStateIndex=1, cycle=True
    ),
    "minMaxStateZoom": gc.MultiStateStepper(
        stateList=[-VJoyAxisMax, VJoyAxisMax], initialStateIndex=0, cycle=True
    ),
    "minMidMaxStateZoom": gc.MultiStateStepper(
        stateList=[-VJoyAxisMax, 0, VJoyAxisMax], initialStateIndex=1, cycle=True
    ),
}


ACInstancesVJoy = {
    # ACInstancesVJoy["generic"].getAxisValue(0, 0)
    "generic": gc.AxesCombiner(
        VJoyAxisMax,  # This also assumes this range setting
        VJoyAxisMax,
        VJoyAxisMax,
    )
    # joystick[2].setRange(-outputVJoy.axisMax, outputVJoy.axisMax)
}


MJInstancesVJoy = {
    # MJInstancesVJoy["default"].getPhysicalAxesValues()
    # MJInstancesVJoy["default"].getLogicalAxesValues()
    "default": gc.MouseJoystick(outputAxisMax=VJoyAxisMax)
}


ASHCPInstancesVJoy = {
    # ASHCPInstancesVJoy["genericCockpitWithRoof"].headPosition(1, 1)
    # ASHCPInstancesVJoy["genericCockpitWithRoof"].plot()
    "genericCockpitWithRoof": gc.AutomaticSimpleCockpitHeadPositioner(
        forwardSidewardViewStart=VJoyAxisMax * 1 / 40,
        sidewardViewStart=VJoyAxisMax * 1 / 4,
        backwardViewStart=VJoyAxisMax * 15 / 16,
        forwardDownwardViewStart=VJoyAxisMax * -1 / 8,
        forwardUpwardViewStart=VJoyAxisMax * 1 / 4,
        forwardSidewardDownwardViewStart=VJoyAxisMax * -1 / 4,
        forwardSidewardUpwardViewStart=VJoyAxisMax * 1 / 4,
        sidewardDownwardViewStart=VJoyAxisMax * -1 / 4,
        sidewardUpwardViewStart=VJoyAxisMax * 1 / 4,
        backwardDownwardViewStart=VJoyAxisMax,
        backwardUpwardViewStart=VJoyAxisMax,
        outputAxisMax=VJoyAxisMax,
    )
}

AAHCPInstancesVJoy = {
    # AAHCPInstancesVJoy["genericFighterCockpit"].headPosition(0, 0)
    # AAHCPInstancesVJoy["genericFighterCockpit"].plot()
    "genericFighterCockpit": gc.AutomaticAdvancedCockpitHeadPositioner(
        multiPolygonsDomain=[
            [
                [
                    [VJoyAxisMax * 1 / 40, -VJoyAxisMax],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax],
                    [VJoyAxisMax, VJoyAxisMax],
                    [VJoyAxisMax, -VJoyAxisMax],
                ],
            ],
            [
                [
                    [0, -VJoyAxisMax],
                    [0, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax],
                    [VJoyAxisMax, VJoyAxisMax],
                    [VJoyAxisMax, -VJoyAxisMax],
                ],
            ],
            [
                [
                    [0, -VJoyAxisMax],
                    [0, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 1 / 4, -VJoyAxisMax],
                ],
            ],
        ],
        headPositionVectorsRange=[
            [VJoyAxisMax, 0, 0],
            [0, VJoyAxisMax, 0],
            [0, 0, VJoyAxisMax],
        ],
        inputAxisMax=VJoyAxisMax,
        transitionOffsets=0,
        transitionSmoothnesses=100,
        transitionFunctions=lambda x: gc.clippedReLU(x, 1),
        symmetricCockpit=True,
    ),
    # AAHCPInstancesVJoy["genericFighterCockpitWithRoof"].headPosition(0, 0)
    # AAHCPInstancesVJoy["genericFighterCockpitWithRoof"].plot()
    "genericFighterCockpitWithRoof": gc.AutomaticAdvancedCockpitHeadPositioner(
        multiPolygonsDomain=[
            [
                [
                    [VJoyAxisMax * 1 / 40, -VJoyAxisMax],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * 1 / 2],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax * 1 / 2],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax],
                    [VJoyAxisMax, VJoyAxisMax],
                    [VJoyAxisMax, -VJoyAxisMax],
                ],
            ],
            [
                [
                    [0, VJoyAxisMax * 1 / 2],
                    [0, VJoyAxisMax],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * 1 / 2],
                ],
            ],
            [
                [
                    [0, -VJoyAxisMax],
                    [0, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 15 / 16, VJoyAxisMax],
                    [VJoyAxisMax, VJoyAxisMax],
                    [VJoyAxisMax, -VJoyAxisMax],
                ],
            ],
            [
                [
                    [0, -VJoyAxisMax],
                    [0, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 40, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 8, VJoyAxisMax * -1 / 8],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * -1 / 2],
                    [VJoyAxisMax * 1 / 4, -VJoyAxisMax],
                ],
                [
                    [0, VJoyAxisMax * 1 / 2],
                    [0, VJoyAxisMax],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax],
                    [VJoyAxisMax * 1 / 4, VJoyAxisMax * 1 / 2],
                ],
            ],
        ],
        headPositionVectorsRange=[
            [VJoyAxisMax, 0, 0],
            [0, -VJoyAxisMax, 0],
            [0, VJoyAxisMax, 0],
            [0, 0, VJoyAxisMax],
        ],
        inputAxisMax=VJoyAxisMax,
        transitionOffsets=0,
        transitionSmoothnesses=100,
        transitionFunctions=lambda x: gc.clippedReLU(x, 1),
        symmetricCockpit=True,
    ),
    # AAHCPInstancesVJoy["debug"].headPosition(0, VJoyAxisMax)
    # AAHCPInstancesVJoy["debug"].plot()
    # AAHCPInstancesVJoy["debug"].getParameters(True)
    # AAHCPInstancesVJoy["debug"].getParameters(False)
    "debug": gc.AutomaticAdvancedCockpitHeadPositioner(
        multiPolygonsDomain=[
            [
                [
                    [1e3, -VJoyAxisMax + 1e3],
                    [1e3, VJoyAxisMax - 0 * 1e3],
                    [VJoyAxisMax * 1 / 5, VJoyAxisMax * 4],
                    [VJoyAxisMax * 2 / 5, VJoyAxisMax * 5],
                    [VJoyAxisMax * 3 / 5, VJoyAxisMax * 5],
                    [VJoyAxisMax * 4 / 5, VJoyAxisMax * 4],
                    [VJoyAxisMax - 1e3, VJoyAxisMax - 0 * 1e3],
                    [VJoyAxisMax - 1e3, -VJoyAxisMax + 1e3],
                ],
            ],
        ],
        headPositionVectorsRange=[
            [1e4, 0, 0],
        ],
        inputAxisMax=VJoyAxisMax,
        transitionOffsets=1,
        transitionSmoothnesses=0,
        transitionFunctions=lambda x: 1 if x >= 0 else 0,
        # transitionFunctions=lambda x: gc.clippedReLU(x, 1),
        symmetricCockpit=True,
    ),
}
