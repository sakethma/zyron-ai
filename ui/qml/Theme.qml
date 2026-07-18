// ZYRON/ui/qml/Theme.qml
pragma Singleton
import QtQuick 2.15

QtObject {
    readonly property color background: "#060818"
    readonly property color glass: Qt.rgba(1, 1, 1, 0.08)
    readonly property color accent: "#00E5FF"
    readonly property color glow: "#2FDFFF"
    readonly property color textPrimary: "#FFFFFF"
    readonly property color textSecondary: "#8A94B7"
    
    readonly property string fontHeading: "Orbitron"
    readonly property string fontBody: "Inter"
    readonly property string fontMono: "JetBrains Mono"
    
    readonly property int animSpeedFast: 150
    readonly property int animSpeedNormal: 300
    readonly property int animSpeedSlow: 500
}
