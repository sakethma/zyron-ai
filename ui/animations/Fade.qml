// ZYRON/animations/Fade.qml
import QtQuick 2.15

NumberAnimation {
    property: "opacity"
    from: 0.0
    to: 1.0
    duration: 300
    easing.type: Easing.InOutQuad
}
