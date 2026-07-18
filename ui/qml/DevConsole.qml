// ZYRON/ui/qml/DevConsole.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: devConsolePage
    background: Rectangle { color: "transparent" }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        ColumnLayout {
            Text {
                text: "DEVELOPER DIAGNOSTIC CONSOLE"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
            }
            Text {
                text: "AUDIT TOOL EXECUTIONS AND PIPELINE STAGE LATENCIES"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
            }
        }

        // Latency profiling indicators
        RowLayout {
            spacing: 20
            Layout.fillWidth: true
            Layout.preferredHeight: 110

            // STT Latency
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00E5FF"
                ColumnLayout {
                    anchors.centerIn: parent
                    Text { text: "STT TRANSCRIPTION"; font.family: "Orbitron"; color: "#8A94B7"; font.pixelSize: 11 }
                    Text { text: "120 ms"; font.family: "Orbitron"; color: "#00E5FF"; font.pixelSize: 28 }
                }
            }

            // LLM Latency
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#ab00ff"
                ColumnLayout {
                    anchors.centerIn: parent
                    Text { text: "LLM REASONING (Ollama)"; font.family: "Orbitron"; color: "#8A94B7"; font.pixelSize: 11 }
                    Text { text: "1450 ms"; font.family: "Orbitron"; color: "#ab00ff"; font.pixelSize: 28 }
                }
            }

            // TTS Latency
            GlassPanel {
                Layout.fillWidth: true
                Layout.fillHeight: parent
                glowColor: "#00ff88"
                ColumnLayout {
                    anchors.centerIn: parent
                    Text { text: "TTS SYNTHESIS (Piper)"; font.family: "Orbitron"; color: "#8A94B7"; font.pixelSize: 11 }
                    Text { text: "85 ms"; font.family: "Orbitron"; color: "#00ff88"; font.pixelSize: 28 }
                }
            }
        }

        // Raw Tool-call logs list
        GlassPanel {
            Layout.fillWidth: true
            Layout.fillHeight: true
            glowColor: "#ff0055"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 15
                Text {
                    text: "RAW TOOL INVOCATION AUDIT LOG"
                    font.family: "Orbitron"
                    font.pixelSize: 12
                    color: "#ff0055"
                }

                ListView {
                    id: toolAuditLogsList
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    spacing: 12

                    model: ListModel {
                        id: logsModel
                        ListElement { time: "15:12:04"; name: "adjust_volume"; args: "{'level': 60}"; risk: "LOW"; status: "Approved & Executed" }
                        ListElement { time: "15:13:55"; name: "shutdown_system"; args: "{'force': false}"; risk: "HIGH"; status: "Approved by User" }
                        ListElement { time: "15:14:10"; name: "browser_perform_actions"; args: "{'action': 'click'}"; risk: "HIGH"; status: "Cancelled by User" }
                    }

                    delegate: RowLayout {
                        width: toolAuditLogsList.width
                        spacing: 15

                        Text {
                            text: "[" + model.time + "]"
                            font.family: "JetBrains Mono"
                            color: "#8A94B7"
                            font.pixelSize: 11
                        }

                        Text {
                            text: model.name + " " + model.args
                            font.family: "JetBrains Mono"
                            color: "#ffffff"
                            font.pixelSize: 11
                            Layout.fillWidth: true
                        }

                        Text {
                            text: model.status
                            font.family: "Orbitron"
                            font.pixelSize: 11
                            color: model.status.indexOf("Executed") !== -1 || model.status.indexOf("Approved") !== -1 ? "#00ff88" : "#ff0055"
                        }
                    }
                }
            }
        }
    }
}
