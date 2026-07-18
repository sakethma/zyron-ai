// ZYRON/animations/Float.qml
import QtQuick 2.15

SequentialAnimation {
    id: floatAnim
    property alias target: anim.target
    property real baseOffset: 0
    property real travel: 6
    loops: Animation.Infinite
    running: true

    NumberAnimation {
        id: anim
        property: "y"
        from: floatAnim.baseOffset
        to: floatAnim.baseOffset - floatAnim.travel
        duration: 2500
        easing.type: Easing.InOutSine
    }

    NumberAnimation {
        target: anim.target
        property: "y"
        from: floatAnim.baseOffset - floatAnim.travel
        to: floatAnim.baseOffset
        duration: 2500
        easing.type: Easing.InOutSine
    }
}
