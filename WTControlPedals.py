if starting:
    # system.setThreadTiming(TimingTypes.HighresSystemTimer)
    # system.threadExecutionInterval = 1

    import math
    import sys

    # import clr
    # clr.AddReference("SlimDX")
    # import SlimDX

    sys.path.append(
        "C:/Users/Kalocsai_Botond/OneDrive - elte.hu/python_projekt/freePIE_scripts"
    )
    import gameControl as gc
    import gameControlInstances as gci

    # Setting up headtracking vjoy
    outputVJoy = vJoy[1]
    joystick[0].setRange(-outputVJoy.axisMax, outputVJoy.axisMax)

    # Setting up rudder pedals
    joystick[2].setRange(-outputVJoy.axisMax, outputVJoy.axisMax)


# Automatic cockpit head positioning
automaticHeadPosition = gci.AAHCPInstancesVJoy[
    "genericFighterCockpit"  # "genericFighterCockpitWithRoof"
].headPosition(joystick[0].xRotation, joystick[0].yRotation)
outputVJoy.x = automaticHeadPosition[0]
outputVJoy.y = automaticHeadPosition[1]
outputVJoy.z = automaticHeadPosition[2]

# if automaticHeadPosition[0] == 0 and automaticHeadPosition[1] == 0 and automaticHeadPosition[2] == 0:
# 	outputVJoy.x = joystick[0].x
# 	outputVJoy.y = joystick[0].y
# 	outputVJoy.z = joystick[0].z
# else:
# 	outputVJoy.x = automaticHeadPosition[0]
# 	outputVJoy.y = automaticHeadPosition[1]
# 	outputVJoy.z = automaticHeadPosition[2]

# outputVJoy.x = joystick[0].x
# outputVJoy.y = joystick[0].y
# outputVJoy.z = joystick[0].z


diagnostics.watch(joystick[0].xRotation)
diagnostics.watch(joystick[0].yRotation)
diagnostics.watch(outputVJoy.x)
diagnostics.watch(outputVJoy.y)
diagnostics.watch(outputVJoy.z)

# Switch for free looking via right mouse button
# if mouse.getPressed(1):
# 	outputVJoy.setButton(0, gci.MSSInstancesVJoy["freeLooking"].nextState())

# Free looking if right mouse button is pressed
if mouse.rightButton:
    outputVJoy.setButton(0, 1)
else:
    outputVJoy.setButton(0, 0)
diagnostics.watch(joystick[1].getDown(0))


# Out zooming with the Í key
# if keyboard.getPressed(Key.Oem102):
# 		gci.MSSInstancesVJoy["minMidStateZoom"].step()
# outputVJoy.slider = gci.MSSInstancesVJoy["minMidStateZoom"].state

# Out zooming with the Í key in freelooking
if joystick[1].getDown(0):
    if keyboard.getPressed(Key.Oem102):
        gci.MSSInstancesVJoy["minMidStateZoom"].step()
    outputVJoy.slider = gci.MSSInstancesVJoy["minMidStateZoom"].state
else:
    outputVJoy.slider = 0

# Zoom tristate cycling (zoom off, no zoom, zoom in) via mouse middle button
# if mouse.getPressed(2):
#     outputVJoy.slider = gci.MSSInstancesVJoy[
#         "minMidMaxStateZoom"].nextState()

diagnostics.watch(outputVJoy.slider)


# Control with pedals

outputVJoy.rx = gci.ACInstancesVJoy["generic"].axisValue(
    joystick[2].y, joystick[2].zRotation
)
diagnostics.watch(joystick[2].y)
diagnostics.watch(joystick[2].zRotation)
diagnostics.watch(outputVJoy.rx)
