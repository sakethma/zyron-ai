// ZYRON/animations/GlowPulse.qml
import QtQuick 2.15

SequentialAnimation {
    id: root
    property alias target: anim1.target
    property alias property: anim1.property
    loops: Animation.Infinite
    running: true

    NumberAnimation {
        id: anim1
        from: 0.15
        to: 0.45
        duration: 1500
        easing.type: Easing.InOutQuad
    }

    NumberAnimation {
        target: anim1.target
        property: anim1.property
        from: 0.45
        to: 0.15
        duration: 1500
        easing.type: Easing.InOutQuad
    }
}
