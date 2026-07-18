// ZYRON/widgets/GlowButton.qml
import QtQuick 2.15
import QtQuick.Controls 2.15

Button {
    id: control
    property color glowColor: "#00f0ff"
    
    font.family: "Orbitron"
    font.pixelSize: 13
    font.bold: true

    contentItem: Text {
        text: control.text
        font: control.font
        opacity: enabled ? 1.0 : 0.3
        color: control.hovered ? "#ffffff" : control.glowColor
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
        
        Behavior on color { ColorAnimation { duration: 150 } }
    }

    background: Rectangle {
        implicitWidth: 200
        implicitHeight: 40
        opacity: enabled ? 1.0 : 0.3
        color: control.down ? "#161b2b" : (control.hovered ? "#1f243a" : "#0d101a")
        border.color: control.hovered ? "#ffffff" : control.glowColor
        border.width: 1
        radius: 6

        Behavior on color { ColorAnimation { duration: 150 } }
        Behavior on border.color { ColorAnimation { duration: 150 } }
    }
}
