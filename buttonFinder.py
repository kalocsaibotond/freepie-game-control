if starting:
    numberOfMouseButtons = 10

    numberOfJoysticks = 10
    numberOfMaximalJoystickButtonsOnJoytick = 100

# Keyboard key identification
for possibleKeyIndex in dir(Key):
    key = getattr(Key, possibleKeyIndex)
    try:
        if keyboard.getPressed(key):
            diagnostics.debug(
                "Keyboard key got pressed with the index: Key.%s" % (key,)
            )
    except:
        pass

# Mouse key identification
for possibleButtonIndex in range(numberOfMouseButtons):
    try:
        if mouse.getPressed(possibleButtonIndex):
            diagnostics.debug(
                "Mouse button got pressed with the index: %s ." % (possibleButtonIndex,)
            )
    except:
        pass


# Joystick key identification
for joystickIndex in range(numberOfJoysticks):
    for possibleButtonIndex in range(numberOfMaximalJoystickButtonsOnJoytick):
        try:
            if joystick[joystickIndex].getPressed(possibleButtonIndex):
                diagnostics.debug(
                    "Joystick button got pressed with the joystick index % and button index %s ."
                    % (
                        joystickIndex,
                        possibleButtonIndex,
                    )
                )
        except:
            pass
