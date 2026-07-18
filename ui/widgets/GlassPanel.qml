// ZYRON/widgets/GlassPanel.qml
import QtQuick 2.15
import QtQuick.Effects


Item {
    id: root
    property color glowColor: "#00E5FF"
    property real radius: 16
    default property alias content: container.data

    // 1. Invisible source item representing the physical glass shape
    Rectangle {
        id: glassBase
        anchors.fill: parent
        radius: root.radius
        color: Qt.rgba(0.06, 0.08, 0.24, 0.4) // Glass opacity background
        border.color: Qt.rgba(root.glowColor.r, root.glowColor.g, root.glowColor.b, 0.15)
        border.width: 1
        visible: false // Hidden because MultiEffect will render it with filters
    }

    // 2. GPU-Composited MultiEffect providing both blur and glow-shadows in a single pass
    MultiEffect {
        id: effect
        source: glassBase
        anchors.fill: glassBase
        
        // GPU blur properties
        blurEnabled: true
        blur: 1.0

        
        // Glow / Drop Shadow properties
        shadowEnabled: true
        shadowColor: Qt.rgba(root.glowColor.r, root.glowColor.g, root.glowColor.b, 0.3)
        shadowBlur: 1.0
        shadowHorizontalOffset: 0
        shadowVerticalOffset: 4

    }

    // 3. Nested layout wrapper
    Item {
        id: container
        anchors.fill: parent
        anchors.margins: 16
    }
}
