// ZYRON/animations/Ripple.qml
import QtQuick 2.15

Rectangle {
    id: ripple
    width: 0
    height: 0
    radius: width / 2
    color: Qt.rgba(0.0, 0.9, 1.0, 0.25) // Light cyan translucent fill
    visible: false

    property real maxRadius: 100
    property real targetX: 0
    property real targetY: 0

    function trigger(x, y) {
        targetX = x;
        targetY = y;
        anim.restart();
    }

    ParallelAnimation {
        id: anim
        onStarted: {
            ripple.visible = true;
            ripple.x = targetX;
            ripple.y = targetY;
        }
        onStopped: {
            ripple.visible = false;
        }

        NumberAnimation {
            target: ripple
            properties: "width,height"
            from: 0
            to: ripple.maxRadius * 2
            duration: 400
            easing.type: Easing.OutQuad
        }

        NumberAnimation {
            target: ripple
            property: "opacity"
            from: 0.8
            to: 0.0
            duration: 400
            easing.type: Easing.OutQuad
        }

        // Keep centered
        NumberAnimation {
            target: ripple
            property: "x"
            from: targetX
            to: targetX - ripple.maxRadius
            duration: 400
            easing.type: Easing.OutQuad
        }
        NumberAnimation {
            target: ripple
            property: "y"
            from: targetY
            to: targetY - ripple.maxRadius
            duration: 400
            easing.type: Easing.OutQuad
        }
    }
}
