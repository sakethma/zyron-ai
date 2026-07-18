// ZYRON/animations/PulseAnimation.qml
import QtQuick 2.15

SequentialAnimation {
    id: pulse
    property alias target: scaleAnim.target
    loops: Animation.Infinite
    running: false

    PropertyAnimation {
        id: scaleAnim
        property: "scale"
        from: 1.0
        to: 1.15
        duration: 800
        easing.type: Easing.InOutQuad
    }

    PropertyAnimation {
        property: "scale"
        from: 1.15
        to: 1.0
        duration: 800
        easing.type: Easing.InOutQuad
    }
}
