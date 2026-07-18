// ZYRON/ui/qml/Downloads.qml
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../widgets"

Page {
    id: downloadsPage
    background: Rectangle { color: "transparent" }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 40
        spacing: 20

        ColumnLayout {
            Text {
                text: "OFFLINE MODEL DOWNLOADS"
                font.family: "Orbitron"
                font.pixelSize: 26
                color: "#ffffff"
            }
            Text {
                text: "DOWNLOAD AND CACHE LOCAL AI WEIGHTS AND RUNTIMES"
                font.family: "Inter"
                font.pixelSize: 10
                color: "#8A94B7"
            }
        }

        // List of offline weights
        GlassPanel {
            Layout.fillWidth: true
            Layout.fillHeight: true
            glowColor: "#ab00ff"

            ListView {
                id: downloadsList
                anchors.fill: parent
                anchors.margins: 15
                spacing: 20
                clip: true

                model: ListModel {
                    id: downloadsModel
                    ListElement { name: "Gemma 3 4B Instruct"; size: "2.8 GB"; progress: 1.0; status: "Cached" }
                    ListElement { name: "faster-whisper-tiny-en"; size: "75 MB"; progress: 1.0; status: "Cached" }
                    ListElement { name: "Piper TTS Voice (en_US-lessac)"; size: "15 MB"; progress: 0.0; status: "Missing" }
                    ListElement { name: "InsightFace buffalo_l ONNX"; size: "120 MB"; progress: 0.0; status: "Missing" }
                }

                delegate: ColumnLayout {
                    width: downloadsList.width
                    spacing: 8

                    RowLayout {
                        width: parent.width
                        Text {
                            text: model.name + " (" + model.size + ")"
                            font.family: "Orbitron"
                            font.bold: true
                            font.pixelSize: 13
                            color: "#ffffff"
                            Layout.fillWidth: true
                        }
                        Text {
                            text: model.status
                            font.family: "Orbitron"
                            font.pixelSize: 12
                            color: model.status === "Cached" ? "#00ff88" : "#ff0055"
                        }
                        GlowButton {
                            text: model.status === "Cached" ? "REDOWNLOAD" : "DOWNLOAD"
                            glowColor: model.status === "Cached" ? "#8A94B7" : "#00E5FF"
                            Layout.preferredWidth: 120
                            onClicked: {
                                if (model.status !== "Cached") {
                                    model.status = "Downloading...";
                                    // Start download simulation
                                    downloadTimer.targetModelIndex = index;
                                    downloadTimer.restart();
                                }
                            }
                        }
                    }

                    // Progress indicators
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 4
                        color: "#161b2b"
                        radius: 2
                        Rectangle {
                            height: parent.height
                            width: parent.width * model.progress
                            color: "#ab00ff"
                            radius: 2
                            Behavior on width { NumberAnimation { duration: 300 } }
                        }
                    }
                }
            }
        }
    }

    Timer {
        id: downloadTimer
        interval: 500
        repeat: true
        property int targetModelIndex: 0
        onTriggered: {
            var currentProg = downloadsModel.get(targetModelIndex).progress;
            if (currentProg < 1.0) {
                downloadsModel.setProperty(targetModelIndex, "progress", currentProg + 0.1);
            } else {
                downloadsModel.setProperty(targetModelIndex, "status", "Cached");
                downloadTimer.stop();
            }
        }
    }
}
