// ZYRON/ui/qml/PluginManager.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: pluginManagerPage
    background: Rectangle { color: "transparent" }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        ColumnLayout {
            Text {
                text: "EXTENSIBLE PLUGIN REGISTRY"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
            }
            Text {
                text: "LOAD OR TOGGLE ADD-ON SKILL MODULES"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
            }
        }

        // Search and upload buttons
        RowLayout {
            Layout.fillWidth: true
            spacing: 20

            Text {
                text: "Installed Plugins (3)"
                font.family: "Orbitron"
                font.pixelSize: 14
                color: "#00E5FF"
            }

            Item { Layout.fillWidth: true }

            GlowButton {
                text: "INSTALL NEW PLUGIN..."
                glowColor: "#00ff88"
                Layout.preferredWidth: 200
                onClicked: {
                    // Open a file dialog or directory picker in production
                    print("Open folder file dialog to install new plugin stub")
                }
            }
        }

        // Plugin Grid list
        GlassPanel {
            Layout.fillWidth: true
            Layout.fillHeight: true
            glowColor: "#00E5FF"

            ListView {
                id: pluginsList
                anchors.fill: parent
                anchors.margins: 10
                spacing: 15
                clip: true

                model: ListModel {
                    id: pluginsModel
                    ListElement { name: "Weather Service"; desc: "Fetches local weather forecasts offline"; enabled: true; risk: "LOW" }
                    ListElement { name: "System Control Utilities"; desc: "Volume, brightness adjustments"; enabled: true; risk: "LOW" }
                    ListElement { name: "Power Executive"; desc: "Handles computer shutdown and restarts"; enabled: false; risk: "HIGH" }
                }

                delegate: RowLayout {
                    width: pluginsList.width
                    spacing: 15

                    ColumnLayout {
                        Layout.fillWidth: true
                        Text {
                            text: model.name + " (" + model.risk + " RISK)"
                            font.family: "Orbitron"
                            font.bold: true
                            font.pixelSize: 13
                            color: model.risk === "HIGH" ? "#ff0055" : "#00ff88"
                        }
                        Text {
                            text: model.desc
                            font.family: "Inter"
                            font.pixelSize: 12
                            color: "#8A94B7"
                        }
                    }

                    Switch {
                        checked: model.enabled
                        onToggled: {
                            model.enabled = checked;
                            print("Plugin " + model.name + " status toggled: " + checked);
                        }
                    }
                }
            }
        }
    }
}
