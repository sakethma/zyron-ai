// ZYRON/ui/qml/Voice.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"
import "../animations"

Page {
    id: voicePage
    background: Rectangle { color: "transparent" }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 30

        ColumnLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 5
            Text {
                text: "VOICE INTERACTION CORE"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
                Layout.alignment: Qt.AlignHCenter
            }
            Text {
                text: "HYPER-RESPONSIVE LOCAL AUDIO FLOW"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
                Layout.alignment: Qt.AlignHCenter
            }
        }

        Item { Layout.fillHeight: true }

        // Central breathing circle and glow
        Item {
            id: breathingCircleContainer
            Layout.preferredWidth: 260
            Layout.preferredHeight: 260
            Layout.alignment: Qt.AlignHCenter

            // Glow Ring Layer
            Rectangle {
                id: glowRing
                anchors.fill: parent
                radius: width / 2
                color: "transparent"
                border.color: {
                    if (voiceController.voiceState === "LISTENING") return "#00f0ff";
                    if (voiceController.voiceState === "RECORDING") return "#ff0055";
                    if (voiceController.voiceState === "THINKING") return "#ab00ff";
                    if (voiceController.voiceState === "SPEAKING") return "#00ff88";
                    return "#1f2438";
                }
                border.width: 4
                
                // Set opacity/glow intensity based on state
                opacity: {
                    if (voiceController.voiceState === "IDLE") return 0.2;
                    if (voiceController.voiceState === "LISTENING") return 0.6;
                    if (voiceController.voiceState === "SPEAKING") return Math.min(0.3 + voiceController.inputVolume * 0.7, 1.0);
                    return 0.8;
                }

                Behavior on border.color { ColorAnimation { duration: 300 } }
                Behavior on opacity { NumberAnimation { duration: 150 } }
            }

            // Central solid sphere with breathing animation
            Rectangle {
                id: sphere
                width: 140
                height: 140
                radius: 70
                color: Qt.rgba(0.0, 0.9, 1.0, 0.15)
                anchors.centerIn: parent
                
                // Continuous scale breathing animation
                SequentialAnimation on scale {
                    loops: Animation.Infinite
                    running: voiceController.voiceState !== "THINKING"
                    NumberAnimation { from: 1.0; to: 1.08; duration: 1000; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 1.08; to: 1.0; duration: 1000; easing.type: Easing.InOutSine }
                }

                // Waveform-reactive pulse if speaking
                scale: voiceController.voiceState === "SPEAKING" ? (1.0 + voiceController.inputVolume * 0.25) : 1.0
            }
        }

        Item { Layout.fillHeight: true }

        // Dynamic Waveform canvas
        Waveform {
            id: visualWave
            Layout.fillWidth: true
            Layout.preferredHeight: 120
            active: voiceController.voiceState !== "IDLE"
            amplitude: voiceController.inputVolume
        }

        // State indicator text & manual override buttons
        ColumnLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 15

            Text {
                text: voiceController.voiceState
                font.family: "Orbitron"
                font.pixelSize: 18
                font.bold: true
                color: {
                    if (voiceController.voiceState === "LISTENING") return "#00f0ff";
                    if (voiceController.voiceState === "RECORDING") return "#ff0055";
                    if (voiceController.voiceState === "THINKING") return "#ab00ff";
                    if (voiceController.voiceState === "SPEAKING") return "#00ff88";
                    return "#8A94B7";
                }
                Layout.alignment: Qt.AlignHCenter

                // Cross-fade on text change
                Behavior on color { ColorAnimation { duration: 250 } }
            }

            GlowButton {
                text: voiceController.voiceState === "IDLE" ? "START LISTENING MODE" : "STOP MIC STREAM"
                glowColor: voiceController.voiceState === "IDLE" ? "#00E5FF" : "#ff0055"
                Layout.preferredWidth: 240
                Layout.alignment: Qt.AlignHCenter
                onClicked: voiceController.toggleVoiceSession()
            }

            // Dialogue Display Card
            Rectangle {
                visible: voiceController.lastQuery !== "" || voiceController.lastReply !== ""
                Layout.preferredWidth: 600
                Layout.preferredHeight: 180
                color: "#bb0a0b16" // Rich dark transparent background
                border.color: {
                    if (voiceController.voiceState === "RECORDING") return "#ff0055";
                    if (voiceController.voiceState === "THINKING") return "#ab00ff";
                    if (voiceController.voiceState === "SPEAKING") return "#00ff88";
                    return "#1f2438"; // Cyberpunk theme gray
                }
                border.width: 1
                radius: 12
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 20

                // ScrollView for long responses
                ScrollView {
                    anchors.fill: parent
                    anchors.margins: 15
                    clip: true

                    ColumnLayout {
                        width: parent.width - 15
                        spacing: 12

                        // User query box
                        RowLayout {
                            visible: voiceController.lastQuery !== ""
                            Layout.fillWidth: true
                            spacing: 8
                            
                            Rectangle {
                                width: 4
                                Layout.preferredHeight: userQueryCol.implicitHeight
                                color: "#00E5FF" // Neon cyan accent for user
                                radius: 2
                            }
                            
                            ColumnLayout {
                                id: userQueryCol
                                Layout.fillWidth: true
                                spacing: 2
                                Text {
                                    text: "YOU"
                                    font.family: "Orbitron"
                                    font.pixelSize: 10
                                    font.bold: true
                                    color: "#8A94B7"
                                }
                                Text {
                                    text: voiceController.lastQuery
                                    font.family: "Inter"
                                    font.pixelSize: 13
                                    color: "#00E5FF"
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }
                        }

                        // Separator line
                        Rectangle {
                            visible: voiceController.lastQuery !== "" && voiceController.lastReply !== ""
                            Layout.fillWidth: true
                            height: 1
                            color: Qt.rgba(255, 255, 255, 0.05)
                        }

                        // Zyron reply box
                        RowLayout {
                            visible: voiceController.lastReply !== ""
                            Layout.fillWidth: true
                            spacing: 8
                            
                            Rectangle {
                                width: 4
                                Layout.preferredHeight: zyronReplyCol.implicitHeight
                                color: "#00ff88" // Neon green accent for assistant
                                radius: 2
                            }
                            
                            ColumnLayout {
                                id: zyronReplyCol
                                Layout.fillWidth: true
                                spacing: 2
                                Text {
                                    text: "ZYRON"
                                    font.family: "Orbitron"
                                    font.pixelSize: 10
                                    font.bold: true
                                    color: "#8A94B7"
                                }
                                Text {
                                    text: voiceController.lastReply
                                    font.family: "Inter"
                                    font.pixelSize: 13
                                    color: "#ffffff"
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }
                        }
                    }
                }
            }
        }

        Item { Layout.fillHeight: true }
    }
}
