// ZYRON/animations/Slide.qml
import QtQuick 2.15

NumberAnimation {
    property: "x"
    from: 50
    to: 0
    duration: 350
    easing.type: Easing.OutCubic
}
