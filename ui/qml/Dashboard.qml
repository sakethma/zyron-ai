// ZYRON/ui/qml/Dashboard.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"
import "../animations"

Page {
    id: dashboardPage
    background: Rectangle { color: "transparent" }

    // Staggered loading trigger
    property bool animatedIn: false
    Component.onCompleted: animatedIn = true

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 25

        // Header Title Widget
        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                Text {
                    text: "ZYRON CONTROL DASHBOARD"
                    font.family: "Orbitron"
                    font.pixelSize: 28
                    color: "#ffffff"
                }
                Text {
                    text: "LOCAL ENVIRONMENT TELEMETRY"
                    font.family: "Inter"
                    font.pixelSize: 11
                    color: "#8A94B7"
                }
            }
            Item { Layout.fillWidth: true }
        }

        // Live grid layout for tiles
        GridLayout {
            columns: 3
            rows: 2
            Layout.fillWidth: true
            Layout.fillHeight: true
            columnSpacing: 20
            rowSpacing: 20

            // 1. Time / Date tile
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00E5FF"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity { NumberAnimation { duration: 300; easing.type: Easing.OutQuad } }
                Behavior on scale { NumberAnimation { duration: 350; easing.type: Easing.OutBack } }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 5
                    Text {
                        id: clockText
                        text: "15:15"
                        font.family: "Orbitron"
                        font.pixelSize: 38
                        color: "#ffffff"
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Text {
                        text: "JULY 18, 2026"
                        font.family: "Inter"
                        font.pixelSize: 11
                        color: "#8A94B7"
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // 2. CPU / Hardware Status
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#2FDFFF"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity {
                    SequentialAnimation {
                        PauseAnimation { duration: 50 }
                        NumberAnimation { duration: 300; easing.type: Easing.OutQuad }
                    }
                }
                Behavior on scale {
                    SequentialAnimation {
                        PauseAnimation { duration: 50 }
                        NumberAnimation { duration: 350; easing.type: Easing.OutBack }
                    }
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 8
                    Text {
                        text: "CPU LOAD"
                        font.family: "Orbitron"
                        font.pixelSize: 12
                        color: "#8A94B7"
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Text {
                        text: systemController.cpuUsage.toFixed(1) + "%"
                        font.family: "Orbitron"
                        font.pixelSize: 42
                        color: "#00E5FF"
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // 3. RAM / Memory Status
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#ab00ff"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity {
                    SequentialAnimation {
                        PauseAnimation { duration: 100 }
                        NumberAnimation { duration: 300; easing.type: Easing.OutQuad }
                    }
                }
                Behavior on scale {
                    SequentialAnimation {
                        PauseAnimation { duration: 100 }
                        NumberAnimation { duration: 350; easing.type: Easing.OutBack }
                    }
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 8
                    Text {
                        text: "RAM LOAD"
                        font.family: "Orbitron"
                        font.pixelSize: 12
                        color: "#8A94B7"
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Text {
                        text: systemController.ramUsage.toFixed(1) + "%"
                        font.family: "Orbitron"
                        font.pixelSize: 42
                        color: "#ab00ff"
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // 4. Connectivity / Internet Status
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00ff88"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity {
                    SequentialAnimation {
                        PauseAnimation { duration: 150 }
                        NumberAnimation { duration: 300; easing.type: Easing.OutQuad }
                    }
                }
                Behavior on scale {
                    SequentialAnimation {
                        PauseAnimation { duration: 150 }
                        NumberAnimation { duration: 350; easing.type: Easing.OutBack }
                    }
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 8
                    Text {
                        text: "INTERNET CONNECTION"
                        font.family: "Orbitron"
                        font.pixelSize: 11
                        color: "#8A94B7"
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Text {
                        text: "OFFLINE STATE"
                        font.family: "Orbitron"
                        font.pixelSize: 22
                        color: "#00ff88"
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // 5. Weather Tile
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#ffa000"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity {
                    SequentialAnimation {
                        PauseAnimation { duration: 200 }
                        NumberAnimation { duration: 300; easing.type: Easing.OutQuad }
                    }
                }
                Behavior on scale {
                    SequentialAnimation {
                        PauseAnimation { duration: 200 }
                        NumberAnimation { duration: 350; easing.type: Easing.OutBack }
                    }
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    spacing: 8
                    Text {
                        text: "LOCAL WEATHER"
                        font.family: "Orbitron"
                        font.pixelSize: 11
                        color: "#8A94B7"
                        Layout.alignment: Qt.AlignHCenter
                    }
                    Text {
                        text: "72°F / SUNNY"
                        font.family: "Orbitron"
                        font.pixelSize: 22
                        color: "#ffa000"
                        Layout.alignment: Qt.AlignHCenter
                    }
                }
            }

            // 6. Recent Commands Log list
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#ff0055"
                
                opacity: dashboardPage.animatedIn ? 1.0 : 0.0
                scale: dashboardPage.animatedIn ? 1.0 : 0.9
                Behavior on opacity {
                    SequentialAnimation {
                        PauseAnimation { duration: 250 }
                        NumberAnimation { duration: 300; easing.type: Easing.OutQuad }
                    }
                }
                Behavior on scale {
                    SequentialAnimation {
                        PauseAnimation { duration: 250 }
                        NumberAnimation { duration: 350; easing.type: Easing.OutBack }
                    }
                }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    Text {
                        text: "RECENT LOGS"
                        font.family: "Orbitron"
                        font.pixelSize: 11
                        color: "#8A94B7"
                    }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        model: ["SYS: System loaded", "STT: Pipeline configured", "DB: Connection ready"]
                        delegate: Text {
                            text: modelData
                            font.family: "Inter"
                            font.pixelSize: 11
                            color: "#ffffff"
                        }
                    }
                }
            }
        }
    }
}
